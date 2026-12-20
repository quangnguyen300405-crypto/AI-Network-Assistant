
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
Chỉ trả về JSON đúng dạng: {"route": "<nhãn>"}"""

KEYWORDS = {
    "troubleshoot": [
        "lỗi", "không vào được", "mất mạng", "mất kết nối",
        "không kết nối", "không truy cập được", "không có mạng",
        "ping không", "timeout", "169.254", "bị chậm",
        "không hoạt động", "bị disconnect"
    ],

    "command": [
        "lệnh", "cấu hình", "configure",
        "show ", "interface ",
        "ip address", "ipconfig",
        "tracert", "traceroute", "nslookup",
        "no shutdown", "shutdown",
        "switchport", "router ospf"
    ],

    "chitchat": [
        "xin chào", "chào bạn", "cảm ơn", "hello",
        "hi bạn", "tạm biệt"
    ],
}

# Các từ/cụm từ thường cho thấy câu hỏi thuộc kiến thức mạng
NETWORK_KEYWORDS = [
    "tcp", "udp", "ip", "dns", "dhcp", "osi", "vlan",
    "router", "switch", "subnet", "gateway", "ping",
    "wifi", "wi-fi", "ethernet", "địa chỉ mạng",
    "mạng máy tính", "cisco", "firewall", "http",
    "https", "mac address", "routing", "nat"
]


def keyword_route(question: str):
    q = question.lower()

    # Kiểm tra các nhãn có dấu hiệu rõ ràng trước
    for route_name in ["chitchat", "troubleshoot", "command"]:
        if any(word in q for word in KEYWORDS[route_name]):
            return route_name

    # Nếu có thuật ngữ mạng, ưu tiên theory
    if any(word in q for word in NETWORK_KEYWORDS):
        return "theory"

    # None nghĩa là chưa đủ thông tin để phân loại
    return None


def route(question: str) -> str:
    # Ưu tiên phân loại nhanh bằng từ khóa
    quick_result = keyword_route(question)

    if quick_result is not None:
        return quick_result

    # Chỉ gọi Gemini khi không phân loại được
    try:
        out = ask(
            [{"role": "user", "content": question}],
            system=ROUTER_SYSTEM,
            model=MODEL_FAST,
            max_tokens=100
        )

        out = (
            out.strip()
            .removeprefix("```json")
            .removeprefix("```")
            .removesuffix("```")
            .strip()
        )

        label = json.loads(out)["route"]

        if label in ROUTES:
            return label

    except Exception as e:
        print(f"Router fallback: {e}")

    # Mặc định khi Gemini không phân loại được
    return "off_topic"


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
