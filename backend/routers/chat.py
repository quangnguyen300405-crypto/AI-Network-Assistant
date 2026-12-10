
import sys
import logging
import threading

from pathlib import Path

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text

from database import engine
from routers.users import get_current_user


# Cho phép backend tìm thấy package src ở thư mục gốc
PROJECT_ROOT = Path(__file__).resolve().parents[2]

if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))


from src.main import generate_answer, KnowledgeBase


logger = logging.getLogger(__name__)

router = APIRouter(
    prefix="/conversations",
    tags=["Chatbot"]
)


# Dữ liệu người dùng gửi lên
class ChatRequest(BaseModel):
    content: str = Field(
        min_length=1,
        max_length=10000
    )


# Khởi tạo KnowledgeBase khi cần, không tải ngay lúc khởi động API
_knowledge_base = None
_kb_lock = threading.Lock()


def get_knowledge_base():
    global _knowledge_base

    if _knowledge_base is None:
        with _kb_lock:
            if _knowledge_base is None:
                _knowledge_base = KnowledgeBase()

    return _knowledge_base


@router.post("/{conversation_id}/chat")
def chat(
    conversation_id: int,
    request: ChatRequest,
    current_user: dict = Depends(get_current_user)
):

    # 1. Kiểm tra quyền sở hữu hội thoại
    with engine.connect() as connection:

        conversation = connection.execute(
            text("""
                SELECT id
                FROM conversations
                WHERE id = :conversation_id
                  AND user_id = :user_id
            """),
            {
                "conversation_id": conversation_id,
                "user_id": current_user["id"]
            }
        ).first()

        if not conversation:
            raise HTTPException(
                status_code=404,
                detail="Không tìm thấy cuộc hội thoại"
            )

        # 2. Lấy 10 tin nhắn gần nhất làm lịch sử
        rows = connection.execute(
            text("""
                SELECT role, content
                FROM messages
                WHERE conversation_id = :conversation_id
                ORDER BY id DESC
                LIMIT 10
            """),
            {
                "conversation_id": conversation_id
            }
        ).mappings().all()

        # Đảo lại để lịch sử theo thứ tự thời gian
        history = [
            {
                "role": row["role"],
                "content": row["content"]
            }
            for row in reversed(rows)
        ]

    # 3. Khởi tạo RAG
    try:
        kb = get_knowledge_base()

    except Exception:
        logger.exception("Không thể khởi tạo KnowledgeBase")

        raise HTTPException(
            status_code=503,
            detail="Không thể khởi tạo hệ thống tìm kiếm tài liệu"
        )

    # 4. Gọi Router -> RAG -> Gemini
    try:
        result = generate_answer(
            question=request.content,
            history=history,
            kb=kb
        )

    except Exception:
        logger.exception("Lỗi khi xử lý câu hỏi bằng AI")

        raise HTTPException(
            status_code=502,
            detail="Không thể nhận câu trả lời từ hệ thống AI"
        )

    # 5. Lưu cả câu hỏi và câu trả lời vào database
    with engine.begin() as connection:

        # Kiểm tra lại quyền sở hữu trước khi ghi dữ liệu
        conversation = connection.execute(
            text("""
                SELECT id
                FROM conversations
                WHERE id = :conversation_id
                  AND user_id = :user_id
            """),
            {
                "conversation_id": conversation_id,
                "user_id": current_user["id"]
            }
        ).first()

        if not conversation:
            raise HTTPException(
                status_code=404,
                detail="Không tìm thấy cuộc hội thoại"
            )

        # Lưu câu hỏi
        user_result = connection.execute(
            text("""
                INSERT INTO messages
                    (conversation_id, role, content)
                VALUES
                    (:conversation_id, 'user', :content)
            """),
            {
                "conversation_id": conversation_id,
                "content": request.content
            }
        )

        user_message_id = user_result.lastrowid

        # Lưu câu trả lời AI
        assistant_result = connection.execute(
            text("""
                INSERT INTO messages
                    (conversation_id, role, content)
                VALUES
                    (:conversation_id, 'assistant', :content)
            """),
            {
                "conversation_id": conversation_id,
                "content": result["answer"]
            }
        )

        assistant_message_id = assistant_result.lastrowid

        # Cập nhật thời gian hoạt động
        connection.execute(
            text("""
                UPDATE conversations
                SET updated_at = CURRENT_TIMESTAMP
                WHERE id = :conversation_id
            """),
            {
                "conversation_id": conversation_id
            }
        )

    # 6. Trả kết quả cho người dùng
    return {
        "message": "Chat thành công",
        "conversation_id": conversation_id,
        "user_message_id": user_message_id,
        "assistant_message_id": assistant_message_id,
        "route": result["route"],
        "answer": result["answer"],
        "sources": result["sources"]
    }
