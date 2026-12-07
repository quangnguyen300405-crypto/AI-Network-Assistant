import glob
import os
from llm import ask

DOCS_DIR = os.path.join(os.path.dirname(__file__), "..", "docs")


def load_docs():
    parts = []
    for path in glob.glob(os.path.join(DOCS_DIR, "*.md")):
        with open(path, encoding="utf-8") as f:
            parts.append(f'<document name="{os.path.basename(path)}">\n{f.read()}\n</document>')
    return "\n\n".join(parts)


SYSTEM = f"""Bạn là trợ lý học tập và xử lý sự cố mạng máy tính.
Chỉ trả lời dựa trên tài liệu bên dưới. Nếu tài liệu không đủ thông tin,
hãy nói rõ và ghi chú phần nào là kiến thức ngoài tài liệu.

{load_docs()}
"""

if __name__ == "__main__":
    print(f"Đã nạp {len(SYSTEM)} ký tự tài liệu vào prompt.")
    while True:
        q = input("\nBạn: ")
        if q.lower() in {"exit", "quit"}:
            break
        print("Bot:", ask([{"role": "user", "content": q}], system=SYSTEM))