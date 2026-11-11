
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, EmailStr, Field
from sqlalchemy import text
from sqlalchemy.exc import IntegrityError
from pwdlib import PasswordHash

from database import engine
import os

from datetime import datetime, timedelta, timezone

import jwt

from fastapi import Depends
from fastapi.security import HTTPBearer, HTTPAuthorizationCredentials
class UserLogin(BaseModel):
    identifier: str = Field(min_length=3, max_length=255)
    password: str = Field(min_length=1, max_length=128)
def create_access_token(user_id: int):
    expire_time = datetime.now(timezone.utc) + timedelta(
        minutes=JWT_EXPIRE_MINUTES
    )

    payload = {
        "sub": str(user_id),
        "exp": expire_time
    }

    token = jwt.encode(
        payload,
        JWT_SECRET_KEY,
        algorithm=JWT_ALGORITHM
    )

    return token

# Tạo router dành cho chức năng tài khoản
router = APIRouter(
    prefix="/users",
    tags=["Users"]
)

# Công cụ băm mật khẩu
password_hash = PasswordHash.recommended()
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
JWT_ALGORITHM = os.getenv("JWT_ALGORITHM", "HS256")
JWT_EXPIRE_MINUTES = int(
    os.getenv("JWT_EXPIRE_MINUTES", "60")
)
security = HTTPBearer()
if not JWT_SECRET_KEY:
    raise RuntimeError("Chua cau hinh JWT_SECRET_KEY trong .env")

# Cấu trúc dữ liệu người dùng gửi lên
class UserRegister(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    password: str = Field(min_length=8, max_length=128)


# API đăng ký tài khoản
@router.post("/register", status_code=201)
def register(user: UserRegister):

    # Kiểm tra username hoặc email đã tồn tại chưa
    check_query = text("""
        SELECT id
        FROM users
        WHERE username = :username OR email = :email
        LIMIT 1
    """)

    with engine.connect() as connection:
        existing_user = connection.execute(
            check_query,
            {
                "username": user.username,
                "email": str(user.email)
            }
        ).fetchone()

    if existing_user:
        raise HTTPException(
            status_code=409,
            detail="Username hoặc email đã được sử dụng"
        )

    # Băm mật khẩu trước khi lưu
    hashed_password = password_hash.hash(user.password)

    # Lưu tài khoản vào MySQL
    insert_query = text("""
        INSERT INTO users (username, email, password_hash)
        VALUES (:username, :email, :password_hash)
    """)

    try:
        with engine.begin() as connection:
            result = connection.execute(
                insert_query,
                {
                    "username": user.username,
                    "email": str(user.email),
                    "password_hash": hashed_password
                }
            )

            user_id = result.lastrowid

    except IntegrityError:
        raise HTTPException(
            status_code=409,
            detail="Username hoặc email đã được sử dụng"
        )

    return {
        "message": "Đăng ký thành công",
        "user_id": user_id,
        "username": user.username,
        "email": str(user.email)
    }
    
@router.post("/login")
def login(user: UserLogin):

    # Tìm tài khoản theo username hoặc email
    query = text("""
        SELECT id, username, email, password_hash
        FROM users
        WHERE username = :identifier
           OR email = :identifier
        LIMIT 1
    """)

    with engine.connect() as connection:
        account = connection.execute(
            query,
            {"identifier": user.identifier}
        ).mappings().first()

    # Không tìm thấy tài khoản
    if not account:
        raise HTTPException(
            status_code=401,
            detail="Ten dang nhap hoac mat khau khong dung"
        )

    # Kiểm tra mật khẩu với chuỗi Argon2 trong database
    is_valid = password_hash.verify(
        user.password,
        account["password_hash"]
    )

    if not is_valid:
        raise HTTPException(
            status_code=401,
            detail="Ten dang nhap hoac mat khau khong dung"
        )

    # Tạo JWT sau khi xác thực thành công
    access_token = create_access_token(account["id"])

    return {
        "message": "Dang nhap thanh cong",
        "access_token": access_token,
        "token_type": "bearer",
        "user": {
            "id": account["id"],
            "username": account["username"],
            "email": account["email"]
        }
    }
    
    
def get_current_user(
    credentials: HTTPAuthorizationCredentials = Depends(security)
):
    token = credentials.credentials

    try:
        payload = jwt.decode(
            token,
            JWT_SECRET_KEY,
            algorithms=[JWT_ALGORITHM]
        )

        user_id = int(payload["sub"])

    except (jwt.InvalidTokenError, KeyError, TypeError, ValueError):
        raise HTTPException(
            status_code=401,
            detail="Token khong hop le hoac da het han"
        )

    # Kiểm tra tài khoản còn tồn tại trong database không
    query = text("""
        SELECT id, username, email
        FROM users
        WHERE id = :user_id
    """)

    with engine.connect() as connection:
        account = connection.execute(
            query,
            {"user_id": user_id}
        ).mappings().first()

    if not account:
        raise HTTPException(
            status_code=401,
            detail="Tai khoan khong ton tai"
        )

    return dict(account)
@router.get("/me")
def get_my_account(
    current_user: dict = Depends(get_current_user)
):
    return {
        "message": "Xac thuc thanh cong",
        "user": current_user
    }