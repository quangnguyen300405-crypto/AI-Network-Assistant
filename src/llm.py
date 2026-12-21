
import os
import time

from dotenv import load_dotenv
from google import genai
from google.genai import types


# Đọc file .env trong thư mục backend
load_dotenv(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        "backend",
        ".env"
    )
)

# Khởi tạo Gemini
client = genai.Client()

MODEL_MAIN = os.getenv("MODEL_MAIN", "gemini-3.5-flash")
MODEL_FAST = os.getenv("MODEL_FAST", "gemini-3.5-flash")


def ask(messages, system="", model=None, max_tokens=2000, retries=3):
    """
    messages: [{'role': 'user'|'assistant', 'content': '...'}]

    Tự động thử lại khi API gặp lỗi tạm thời:
    - 429: Quá giới hạn yêu cầu
    - 503: Máy chủ quá tải
    - 500, 502, 504: Lỗi máy chủ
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
                model=model or MODEL_MAIN,
                contents=contents,
                config=config
            )

            return resp.text or "(Model không trả về nội dung.)"

        except Exception as e:

            error = str(e).upper()

            # Các lỗi API có thể thử lại
            retry_errors = [
                "429",
                "500",
                "502",
                "503",
                "504",
                "UNAVAILABLE",
                "RESOURCE_EXHAUSTED",
                "INTERNAL",
                "DEADLINE_EXCEEDED"
            ]

            should_retry = any(
                code in error for code in retry_errors
            )

            # Hết số lần thử hoặc lỗi không thể retry
            if not should_retry or attempt == retries - 1:
                raise

            # Thời gian chờ: 2, 4, 8 giây...
            wait_time = 2 ** (attempt + 1)

            print(
                f"[Gemini] API gặp lỗi, "
                f"thử lại lần {attempt + 2}/{retries} "
                f"sau {wait_time} giây..."
            )

            time.sleep(wait_time)


if __name__ == "__main__":

    print("Các model hỗ trợ generateContent:")

    for m in client.models.list():
        if "generateContent" in (m.supported_actions or []):
            print(m.name)
