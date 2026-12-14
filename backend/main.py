
from fastapi import FastAPI
from database import engine
from sqlalchemy import text
from routers.conversations import router as conversations_router
from routers.users import router as users_router
from routers.messages import router as messages_router
from routers.chat import router as chat_router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(
    title="AI Network Assistant API",
    description="Backend cho chatbot kiến thức mạng máy tính",
    version="1.0.0"
)
app.include_router(conversations_router)
app.include_router(messages_router)
# Đăng ký nhóm API tài khoản
app.include_router(users_router)
app.include_router(chat_router)

@app.get("/")
def home():
    return {
        "message": "AI Network Assistant Backend is running!"
    }


@app.get("/db-check")
def check_database():
    with engine.connect() as connection:
        result = connection.execute(
            text("SELECT DATABASE()")
        )
        database_name = result.scalar()

    return {
        "status": "success",
        "database": database_name
    }
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)
