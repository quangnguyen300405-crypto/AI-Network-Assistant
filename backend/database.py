import os

from dotenv import load_dotenv
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

# Đọc thông tin từ file .env
load_dotenv(dotenv_path=os.path.join(os.path.dirname(__file__), ".env"))
print("DB_USER:", os.getenv("DB_USER"))
print("DB_PASSWORD exists:", bool(os.getenv("DB_PASSWORD")))
print("DB_HOST:", os.getenv("DB_HOST"))
print("DB_NAME:", os.getenv("DB_NAME"))
# Lấy thông tin kết nối
connection_url = URL.create(
    drivername="mysql+pymysql",
    username=os.getenv("DB_USER"),
    password=os.getenv("DB_PASSWORD"),
    host=os.getenv("DB_HOST"),
    port=int(os.getenv("DB_PORT", 3306)),
    database=os.getenv("DB_NAME")
)

# Tạo engine kết nối database
engine = create_engine(connection_url)

# Hàm kiểm tra kết nối
def test_connection():
    try:
        with engine.connect() as connection:
            result = connection.execute(text("SELECT DATABASE()"))
            database_name = result.scalar()

            print(f"Ket noi thanh cong den database: {database_name}")

    except Exception as error:
        print("Ket noi that bai!")
        print(error)


if __name__ == "__main__":
    test_connection()