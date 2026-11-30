
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text

from database import engine
from routers.users import get_current_user


router = APIRouter(
    prefix="/conversations",
    tags=["Messages"]
)


# Dữ liệu đầu vào khi gửi tin nhắn
class MessageCreate(BaseModel):
    content: str = Field(
        min_length=1,
        max_length=10000
    )


# API gửi và lưu tin nhắn
@router.post("/{conversation_id}/messages", status_code=201)
def send_message(
    conversation_id: int,
    message: MessageCreate,
    current_user: dict = Depends(get_current_user)
):
    with engine.begin() as connection:

        # Kiểm tra quyền sở hữu cuộc hội thoại
        check_query = text("""
            SELECT id
            FROM conversations
            WHERE id = :conversation_id
              AND user_id = :user_id
        """)

        conversation = connection.execute(
            check_query,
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

        # Lưu tin nhắn
        insert_query = text("""
            INSERT INTO messages (conversation_id, role, content)
            VALUES (:conversation_id, :role, :content)
        """)

        result = connection.execute(
            insert_query,
            {
                "conversation_id": conversation_id,
                "role": "user",
                "content": message.content
            }
        )

        message_id = result.lastrowid

        # Cập nhật thời gian hoạt động
        connection.execute(
            text("""
                UPDATE conversations
                SET updated_at = CURRENT_TIMESTAMP
                WHERE id = :conversation_id
            """),
            {"conversation_id": conversation_id}
        )

        # Lấy lại tin nhắn vừa lưu
        saved_message = connection.execute(
            text("""
                SELECT id, conversation_id, role, content, created_at
                FROM messages
                WHERE id = :message_id
            """),
            {"message_id": message_id}
        ).mappings().first()

    return {
        "message": "Gửi tin nhắn thành công",
        "data": dict(saved_message)
    }


# API lấy lịch sử tin nhắn
@router.get("/{conversation_id}/messages")
def get_messages(
    conversation_id: int,
    current_user: dict = Depends(get_current_user)
):
    with engine.connect() as connection:

        # Kiểm tra quyền sở hữu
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

        # Lấy lịch sử tin nhắn
        result = connection.execute(
            text("""
                SELECT id, conversation_id, role, content, created_at
                FROM messages
                WHERE conversation_id = :conversation_id
                ORDER BY id ASC
            """),
            {"conversation_id": conversation_id}
        ).mappings().all()

        messages = [dict(row) for row in result]

    return {
        "message": "Lấy lịch sử tin nhắn thành công",
        "conversation_id": conversation_id,
        "total_messages": len(messages),
        "messages": messages
    }
