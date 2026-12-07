from llm import ask

SYSTEM = "Bạn là trợ giảng môn Mạng máy tính. Trả lời ngắn gọn, chính xác bằng tiếng Việt."

question = input("Câu hỏi: ")
print("\nTrả lời:", ask([{"role": "user", "content": question}], system=SYSTEM))