
from fastapi import FastAPI
from database import engine
from sqlalchemy import text

from routers.users import router as users_router

app = FastAPI(
    title="AI Network Assistant API",
    description="Backend cho chatbot kiến thức mạng máy tính",
    version="1.0.0"
)


# Đăng ký nhóm API tài khoản
app.include_router(users_router)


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
