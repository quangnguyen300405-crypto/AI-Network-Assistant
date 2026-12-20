import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

client = genai.Client()

MODEL_MAIN = os.getenv("MODEL_MAIN", "gemini-3.5-flash")
MODEL_FAST = os.getenv("MODEL_FAST", "gemini-3.5-flash")
MODEL_FALLBACK = os.getenv("MODEL_FALLBACK", "")

RETRYABLE = ("429", "500", "503", "UNAVAILABLE", "RESOURCE_EXHAUSTED", "DEADLINE")


def _inspect(resp):
    """Trả về (văn_bản, lý_do_kết_thúc, lý_do_chặn_prompt)."""
    text = ""
    try:
        text = resp.text or ""
    except Exception:
        pass
    reason = None
    try:
        reason = str(resp.candidates[0].finish_reason)
    except Exception:
        pass
    block = None
    try:
        block = str(resp.prompt_feedback.block_reason) if resp.prompt_feedback else None
    except Exception:
        pass
    return text, reason, block


def _web_sources(resp):
    """Lấy danh sách (tiêu đề, link) từ kết quả Google Search của Gemini."""
    out, seen = [], set()
    try:
        meta = resp.candidates[0].grounding_metadata
        for ch in (meta.grounding_chunks or []):
            if ch.web and ch.web.uri and ch.web.uri not in seen:
                seen.add(ch.web.uri)
                out.append((ch.web.title or ch.web.uri, ch.web.uri))
    except Exception:
        pass
    return out


def ask(messages, system="", model=None, max_tokens=2000, retries=3,
        temperature=None, use_web=False, sources_out=None):
    """
    use_web=True: bật Google Search. Nguồn tìm được sẽ được thêm vào list sources_out.
    """
    contents = [
        types.Content(
            role="model" if m["role"] == "assistant" else "user",
            parts=[types.Part(text=m["content"])],
        )
        for m in messages
    ]
    tools = [types.Tool(google_search=types.GoogleSearch())] if use_web else None

    models = [model or MODEL_MAIN]
    if MODEL_FALLBACK and MODEL_FALLBACK not in models:
        models.append(MODEL_FALLBACK)

    last_info = ""
    for m in models:
        tokens = max_tokens
        for attempt in range(retries):
            config = types.GenerateContentConfig(
                system_instruction=system or None,
                max_output_tokens=tokens,
                temperature=temperature,
                tools=tools,
            )
            try:
                resp = client.models.generate_content(model=m, contents=contents, config=config)
            except Exception as e:
                msg = str(e)
                if not any(code in msg for code in RETRYABLE):
                    raise
                last_info = msg[:200]
                if "PerDay" in msg:
                    print(f"[{m}] đã hết hạn mức trong ngày, chuyển sang model khác...")
                    break
                wait = 5 * (2 ** attempt)
                print(f"[{m}] đang bận, thử lại sau {wait}s...")
                time.sleep(wait)
                continue

            text, reason, block = _inspect(resp)
            if text.strip():
                if sources_out is not None:
                    sources_out.extend(_web_sources(resp))
                return text

            last_info = f"finish_reason={reason}, block_reason={block}"
            print(f"[{m}] phản hồi rỗng ({last_info}).")

            if reason and "MAX_TOKENS" in reason:
                tokens = min(tokens * 2, 8000)
                print(f"Tăng max_tokens lên {tokens} và thử lại...")
                continue
            if (reason and ("RECITATION" in reason or "SAFETY" in reason)) or block:
                break
            time.sleep(3)

    return (f"(Model không trả về nội dung. Chi tiết: {last_info}. "
            "Hãy thử diễn đạt lại câu hỏi hoặc chạy lại.)")


if __name__ == "__main__":
    for m in client.models.list():
        if "generateContent" in (m.supported_actions or []):
            print(m.name)