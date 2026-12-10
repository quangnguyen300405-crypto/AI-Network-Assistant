import json
from .llm import ask, MODEL_FAST

ROUTES = ["theory", "troubleshoot", "command", "chitchat", "off_topic"]

ROUTER_SYSTEM = """Bạn là bộ phân loại câu hỏi cho chatbot về mạng máy tính.
Chọn đúng MỘT nhãn:
- theory: hỏi khái niệm, giải thích, so sánh kiến thức mạng
- troubleshoot: mô tả sự cố, lỗi, mất kết nối, chậm, cần chẩn đoán
- command: hỏi về lệnh hoặc cấu hình thiết bị (Cisco, Linux, Windows)
- chitchat: chào hỏi, cảm ơn, xã giao
- off_topic: không liên quan đến mạng máy tính
Chỉ trả về JSON đúng dạng, không giải thích: {"route": "<nhãn>"}"""

KEYWORDS = {
    "troubleshoot": ["lỗi", "không vào được", "mất mạng", "chậm", "timeout",
                     "không kết nối", "ping không", "169.254"],
    "command": ["lệnh", "cấu hình", "configure", "show ", "interface", "vlan"],
    "chitchat": ["xin chào", "chào", "cảm ơn", "hello"],
}


def keyword_route(q: str) -> str:
    ql = q.lower()
    for route, words in KEYWORDS.items():
        if any(w in ql for w in words):
            return route
    return "theory"


def route(question: str) -> str:
    try:
        out = ask([{"role": "user", "content": question}],
                  system=ROUTER_SYSTEM, model=MODEL_FAST, max_tokens=300)
        out = out.strip().removeprefix("```json").removeprefix("```").removesuffix("```").strip()
        label = json.loads(out)["route"]
        if label in ROUTES:
            return label
    except Exception:
        pass
    return keyword_route(question)


if __name__ == "__main__":
    tests = [
        "TCP khác UDP chỗ nào?",
        "Laptop báo IP 169.254 và không có mạng",
        "Lệnh đặt IP cho interface trên router Cisco",
        "Cảm ơn bạn nhé",
        "Cách nấu phở bò",
    ]
    for t in tests:
        print(f"{route(t):13} <- {t}")