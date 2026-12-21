from .llm import ask, MODEL_MAIN
from .router import route
from .rag import KnowledgeBase

BASE = (
    "Bạn là trợ lý AI hỗ trợ sinh viên học tập và xử lý sự cố mạng máy tính. "
    "Trả lời bằng tiếng Việt, rõ ràng, có cấu trúc. "
    "Chỉ được sử dụng thông tin từ tài liệu RAG được cung cấp. "
    "Không sử dụng kiến thức bên ngoài tài liệu, không tự suy đoán "
    "hoặc bổ sung thông tin chưa được xác nhận. "
    "Nếu không có đủ dữ liệu, phải thông báo rằng cơ sở dữ liệu "
    "chưa có thông tin phù hợp."
)

PROMPTS = {
    "theory": BASE + " Giải thích khái niệm dễ hiểu, có ví dụ thực tế, liên hệ mô hình OSI/TCP-IP nếu phù hợp.",
    "troubleshoot": """
Bạn là trợ lý kỹ thuật mạng máy tính.

Nhiệm vụ:
Hướng dẫn người dùng chẩn đoán và khắc phục sự cố mạng.

Nguyên tắc:
1. Trả lời trực tiếp vào sự cố được mô tả.
2. Ưu tiên sử dụng tài liệu RAG được cung cấp.
3. Không lặp lại nội dung giữa các tài liệu.
4. Không kết luận nguyên nhân chắc chắn khi chưa có đủ bằng chứng.
5. Phân biệt rõ nguyên nhân đã xác nhận và nguyên nhân có khả năng.
6. Hướng dẫn kiểm tra theo thứ tự, từ đơn giản đến phức tạp.
7. Không tự ý mở rộng sang lý thuyết OSI nếu người dùng không yêu cầu.
8. Nếu bổ sung kiến thức ngoài tài liệu, phải ghi rõ đó là kiến thức bổ sung.
9. Không đưa quá nhiều phương án cùng lúc.
10. Không chào hỏi dài dòng.

Cấu trúc trả lời:
- Nhận định ban đầu: 1-2 câu.
- Các bước kiểm tra: mỗi bước gồm lệnh, cách đọc kết quả và hướng xử lý.
- Kết luận: nêu thông tin cần người dùng cung cấp nếu chưa xác định được lỗi.

Ưu tiên câu trả lời ngắn gọn, dễ thực hiện.
""",
    "command": BASE + " Đưa lệnh trong khối code, giải thích từng tham số, nói rõ lệnh dùng cho thiết bị/hệ điều hành nào.",
    "chitchat": BASE + " Đáp ngắn gọn, thân thiện, mời người dùng đặt câu hỏi về mạng máy tính.",
    "off_topic": BASE + " Câu hỏi nằm ngoài phạm vi. Từ chối lịch sự trong 1-2 câu và gợi ý các chủ đề bạn hỗ trợ.",
}
USE_RAG = {"theory", "troubleshoot", "command"}


def generate_answer(question: str, history: list, kb):
    """
    Xử lý một câu hỏi từ API:
    1. Phân loại câu hỏi.
    2. Tìm tài liệu RAG nếu cần.
    3. Gửi lịch sử và câu hỏi đến Gemini.
    4. Trả về câu trả lời và nguồn tài liệu.
    """

    # Phân loại câu hỏi
    route_name = route(question)

    # Chọn System Prompt tương ứng
    system = PROMPTS[route_name]

    sources = []

    # Tìm kiếm tài liệu nếu câu hỏi thuộc nhóm cần RAG
    if route_name in USE_RAG:
        hits = kb.search(question)

        # Không có dữ liệu phù hợp trong database
        if not hits:
            return {
                "answer": (
                    "Xin lỗi, hiện tại cơ sở dữ liệu của tôi "
                    "chưa có thông tin phù hợp để trả lời câu hỏi này."
                ),
                "route": route_name,
                "sources": []
            }

        ctx = "\n\n".join(
            f'<doc source="{source}">\n{content}\n</doc>'
            for _, source, content in hits
        )

        system += (
            "\n\nQUY TẮC BẮT BUỘC:\n"
            "1. Chỉ sử dụng kiến thức và thông tin từ tài liệu được cung cấp.\n"
            "2. Không sử dụng kiến thức bên ngoài tài liệu để bổ sung câu trả lời.\n"
            "3. Được phép thực hiện phép tính, suy luận logic "
            "và giải thích dựa trên thông tin có trong tài liệu.\n"
            "4. Không tự tạo dữ kiện, công thức hoặc quy tắc chưa có trong tài liệu.\n"
            "5. Nếu tài liệu không chứa thông tin cần thiết để trả lời, "
            "hãy nói 'Dữ liệu hiện tại chưa có thông tin này.'\n"
            "6. Chỉ khẳng định những nội dung được tài liệu hỗ trợ.\n\n"
            + ctx
        )

        sources = sorted({source for _, source, _ in hits})

    # Giới hạn lịch sử để tránh gửi quá nhiều token
    messages = (
        history + [{"role": "user", "content": question}]
    )[-10:]

    # Gọi Gemini
    answer = ask(
        messages,
        system=system,
        model=MODEL_MAIN,
        max_tokens=3000
    )

    return {
        "answer": answer,
        "route": route_name,
        "sources": sources
    }
 

def main():
    print("Đang nạp tài liệu và model embedding...")

    # Khởi tạo KnowledgeBase một lần duy nhất
    kb = KnowledgeBase()

    # Lưu lịch sử hội thoại
    history = []

    print("Chatbot sẵn sàng. Gõ 'exit' để thoát.\n")

    while True:
        question = input("Bạn: ").strip()

        # Bỏ qua câu hỏi rỗng
        if not question:
            continue

        # Thoát chatbot
        if question.lower() in {"exit", "quit"}:
            break

        try:
            # Gọi hàm xử lý câu hỏi
            result = generate_answer(
                question=question,
                history=history,
                kb=kb
            )

            # Hiển thị kết quả
            print(f"\n[route: {result['route']}]")
            print("Bot:", result["answer"])

            if result["sources"]:
                print("Nguồn:", ", ".join(result["sources"]))

            # Cập nhật lịch sử hội thoại
            history.append({
                "role": "user",
                "content": question
            })

            history.append({
                "role": "assistant",
                "content": result["answer"]
            })

            print()

        except Exception as e:
            print(f"\n[Lỗi]: {e}\n")


if __name__ == "__main__":
    main()



