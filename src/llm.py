import os
import time
from dotenv import load_dotenv
from google import genai
from google.genai import types

# Luôn đọc .env ở thư mục gốc, bất kể chạy lệnh từ đâu
load_dotenv(os.path.join(os.path.dirname(__file__), "..", "backend", ".env"))

client = genai.Client()  # tự đọc biến môi trường GEMINI_API_KEY

MODEL_MAIN = os.getenv("MODEL_MAIN", "gemini-3.5-flash")
MODEL_FAST = os.getenv("MODEL_FAST", "gemini-3.5-flash")


def ask(messages, system="", model=None, max_tokens=2000, retries=3):
    """
    messages: [{'role': 'user'|'assistant', 'content': '...'}]
    Trả về chuỗi câu trả lời. Tự thử lại khi bị giới hạn tốc độ (429).
    """
    contents = [
        types.Content(
            role="model" if m["role"] == "assistant" else "user",
            parts=[types.Part(text=m["content"])],
        )
        for m in messages
    ]
    config = types.GenerateContentConfig(
        system_instruction=system or None,
        max_output_tokens=max_tokens,
    )

    for attempt in range(retries):
        try:
            resp = client.models.generate_content(
                model=model or MODEL_MAIN, contents=contents, config=config
            )
            return resp.text or "(Model không trả về nội dung, hãy thử lại.)"
        except Exception as e:
            if "429" in str(e) and attempt < retries - 1:
                time.sleep(15 * (attempt + 1))  # chờ rồi thử lại
            else:
                raise


if __name__ == "__main__":
    # Liệt kê model tài khoản của bạn dùng được, để chọn đúng tên cho .env
    for m in client.models.list():
        if "generateContent" in (m.supported_actions or []):
            print(m.name)