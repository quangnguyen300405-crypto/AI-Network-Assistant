
from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, Field
from sqlalchemy import text

from database import engine
from routers.users import get_current_user

# Tạo router quản lý hội thoại
router = APIRouter(
    prefix="/conversations",
    tags=["Conversations"]
)


# Dữ liệu người dùng gửi khi tạo hội thoại
class ConversationCreate(BaseModel):
    title: str = Field(
        default="Cuộc hội thoại mới",
        min_length=1,
        max_length=255
    )

# Dữ liệu người dùng gửi khi đổi tên hội thoại
class ConversationUpdate(BaseModel):
    title: str = Field(
        min_length=1,
        max_length=255
    )
# API tạo cuộc hội thoại
@router.post("/")
def create_conversation(
    conversation: ConversationCreate,
    current_user: dict = Depends(get_current_user)
):
    query = text("""
        INSERT INTO conversations (user_id, title)
        VALUES (:user_id, :title)
    """)

    with engine.begin() as connection:
        result = connection.execute(
            query,
            {
                "user_id": current_user["id"],
                "title": conversation.title
            }
        )

        conversation_id = result.lastrowid

    return {
        "message": "Tạo cuộc hội thoại thành công",
        "conversation": {
            "id": conversation_id,
            "user_id": current_user["id"],
            "title": conversation.title
        }
    }

# API lấy danh sách cuộc hội thoại của người dùng
@router.get("/")
def get_conversations(
    current_user: dict = Depends(get_current_user)
):
    query = text("""
        SELECT id, title, created_at, updated_at
        FROM conversations
        WHERE user_id = :user_id
        ORDER BY updated_at DESC
    """)

    with engine.connect() as connection:
        result = connection.execute(
            query,
            {"user_id": current_user["id"]}
        )

        conversations = [
            dict(row)
            for row in result.mappings().all()
        ]

    return {
        "message": "Lấy danh sách hội thoại thành công",
        "conversations": conversations
    }

# API xem chi tiết một cuộc hội thoại
@router.get("/{conversation_id}")
def get_conversation(
    conversation_id: int,
    current_user: dict = Depends(get_current_user)
):
    query = text("""
        SELECT id, user_id, title, created_at, updated_at
        FROM conversations
        WHERE id = :conversation_id
          AND user_id = :user_id
    """)

    with engine.connect() as connection:
        conversation = connection.execute(
            query,
            {
                "conversation_id": conversation_id,
                "user_id": current_user["id"]
            }
        ).mappings().first()

    if not conversation:
        raise HTTPException(
            status_code=404,
            detail="Không tìm thấy cuộc hội thoại"
        )

    return {
        "message": "Lấy thông tin cuộc hội thoại thành công",
        "conversation": dict(conversation)
    }

# API đổi tên cuộc hội thoại
@router.patch("/{conversation_id}")
def update_conversation(
    conversation_id: int,
    conversation: ConversationUpdate,
    current_user: dict = Depends(get_current_user)
):
    query = text("""
        UPDATE conversations
        SET title = :title
        WHERE id = :conversation_id
          AND user_id = :user_id
    """)

    with engine.begin() as connection:
        result = connection.execute(
            query,
            {
                "title": conversation.title,
                "conversation_id": conversation_id,
                "user_id": current_user["id"]
            }
        )

        if result.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Không tìm thấy cuộc hội thoại"
            )

    return {
        "message": "Đổi tên cuộc hội thoại thành công",
        "conversation_id": conversation_id,
        "new_title": conversation.title
    }

# API xóa cuộc hội thoại
@router.delete("/{conversation_id}")
def delete_conversation(
    conversation_id: int,
    current_user: dict = Depends(get_current_user)
):
    query = text("""
        DELETE FROM conversations
        WHERE id = :conversation_id
          AND user_id = :user_id
    """)

    with engine.begin() as connection:
        result = connection.execute(
            query,
            {
                "conversation_id": conversation_id,
                "user_id": current_user["id"]
            }
        )

        if result.rowcount == 0:
            raise HTTPException(
                status_code=404,
                detail="Không tìm thấy cuộc hội thoại"
            )

    return {
        "message": "Xóa cuộc hội thoại thành công",
        "conversation_id": conversation_id
    }
