from llm import ask, MODEL_MAIN
from router import route
from rag import KnowledgeBase

BASE = ("Bạn là trợ lý AI hỗ trợ sinh viên học tập và xử lý sự cố mạng máy tính. "
        "Trả lời bằng tiếng Việt, rõ ràng, có cấu trúc.")

PROMPTS = {
    "theory": BASE + " Giải thích khái niệm dễ hiểu, có ví dụ thực tế, liên hệ mô hình OSI/TCP-IP nếu phù hợp.",
    "troubleshoot": BASE + (
        " Chẩn đoán sự cố theo từng bước, đi từ tầng thấp lên cao "
        "(vật lý → liên kết dữ liệu → mạng → ứng dụng). Mỗi bước nêu lệnh kiểm tra và cách đọc kết quả. "
        "Nếu thiếu thông tin, hãy hỏi lại người dùng kết quả của các lệnh cụ thể. "
        "Cảnh báo khi một thao tác có thể làm gián đoạn mạng đang hoạt động."),
    "command": BASE + " Đưa lệnh trong khối code, giải thích từng tham số, nói rõ lệnh dùng cho thiết bị/hệ điều hành nào.",
    "chitchat": BASE + " Đáp ngắn gọn, thân thiện, mời người dùng đặt câu hỏi về mạng máy tính.",
    "off_topic": BASE + " Câu hỏi nằm ngoài phạm vi. Từ chối lịch sự trong 1-2 câu và gợi ý các chủ đề bạn hỗ trợ.",
}
USE_RAG = {"theory", "troubleshoot", "command"}


def main():
    print("Đang nạp tài liệu và model embedding...")
    kb = KnowledgeBase()
    history = []
    print("Chatbot sẵn sàng. Gõ 'exit' để thoát.\n")

    while True:
        q = input("Bạn: ").strip()
        if not q:
            continue
        if q.lower() in {"exit", "quit"}:
            break

        r = route(q)
        system = PROMPTS[r]
        sources = []

        if r in USE_RAG:
            hits = kb.search(q)
            if hits:
                ctx = "\n\n".join(f'<doc source="{s}">\n{t}\n</doc>' for _, s, t in hits)
                system += ("\n\nƯu tiên dùng các tài liệu tham khảo sau. Nếu tài liệu không đủ, "
                           "hãy nói rõ phần nào là kiến thức ngoài tài liệu.\n\n" + ctx)
                sources = sorted({s for _, s, _ in hits})

        history.append({"role": "user", "content": q})
        try:
            answer = ask(history[-10:], system=system, model=MODEL_MAIN, max_tokens=3000)
        except Exception as e:
            history.pop()
            print(f"\n[Lỗi API] {e}\n")
            continue
        history.append({"role": "assistant", "content": answer})

        print(f"\n[route: {r}]")
        print("Bot:", answer)
        if sources:
            print("Nguồn:", ", ".join(sources))
        print()


if __name__ == "__main__":
    main()