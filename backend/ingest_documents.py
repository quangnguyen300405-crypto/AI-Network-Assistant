
import os
import json
import glob

from sentence_transformers import SentenceTransformer
from sqlalchemy import text

from database import engine


# 1. Đường dẫn đến thư mục docs
DOCS_DIR = os.path.join(
    os.path.dirname(__file__), "..", "docs"
)

# 2. Cấu hình model và chunking
MODEL_NAME = "intfloat/multilingual-e5-small"

CHUNK_SIZE = 700
OVERLAP = 100


# 3. Khởi tạo model embedding
model = SentenceTransformer(MODEL_NAME)


# 4. Hàm chia tài liệu thành các chunk
def split_text(content, size=CHUNK_SIZE, overlap=OVERLAP):

    paragraphs = [
        p.strip()
        for p in content.split("\n\n")
        if p.strip()
    ]

    chunks = []
    current = ""

    for paragraph in paragraphs:

        # Xử lý đoạn văn quá dài
        if len(paragraph) > size:

            if current:
                chunks.append(current)
                current = ""

            start = 0

            while start < len(paragraph):
                piece = paragraph[start:start + size]
                chunks.append(piece)
                start += size - overlap

            continue

        candidate = (
            current + "\n\n" + paragraph
            if current else paragraph
        )

        if len(candidate) <= size:
            current = candidate

        else:
            if current:
                chunks.append(current)

            previous = current[-overlap:] if current else ""
            candidate = (previous + "\n" + paragraph).strip()

            current = candidate if len(candidate) <= size else paragraph

    if current:
        chunks.append(current)

    return chunks



# 5. Đọc tài liệu
def load_documents():

    paths = (
        glob.glob(os.path.join(DOCS_DIR, "**", "*.md"), recursive=True)
        + glob.glob(os.path.join(DOCS_DIR, "**", "*.txt"), recursive=True)
    )

    documents = []

    for path in paths:

        with open(path, "r", encoding="utf-8") as file:
            content = file.read()

        pieces = split_text(content)

        if pieces:
            documents.append({
                "title": os.path.basename(path),
                "file_path": os.path.relpath(path, DOCS_DIR),
                "file_type": os.path.splitext(path)[1],
                "chunks": pieces
            })

    return documents



# 6. Chuyển các chunk thành vector
def create_embeddings(documents):

    all_chunks = []

    for document in documents:
        all_chunks.extend(document["chunks"])

    texts = [
        "passage: " + chunk
        for chunk in all_chunks
    ]

    vectors = model.encode(
        texts,
        normalize_embeddings=True
    )

    return vectors


# 7. Lưu tài liệu, chunk và embedding vào TiDB
def save_to_database(documents, vectors):

    vector_index = 0

    with engine.begin() as connection:

        for document in documents:

            # Xóa bản ghi cũ nếu nạp lại cùng file
            connection.execute(
                text("""
                    DELETE FROM documents
                    WHERE file_path = :file_path
                """),
                {"file_path": document["file_path"]}
            )

            # Thêm tài liệu
            result = connection.execute(
                text("""
                    INSERT INTO documents
                    (title, file_path, file_type)
                    VALUES (:title, :file_path, :file_type)
                """),
                {
                    "title": document["title"],
                    "file_path": document["file_path"],
                    "file_type": document["file_type"]
                }
            )

            document_id = result.lastrowid

            # Lưu từng chunk
            for index, chunk in enumerate(document["chunks"]):

                result = connection.execute(
                    text("""
                        INSERT INTO chunks
                        (document_id, chunk_index, content)
                        VALUES (:document_id, :chunk_index, :content)
                    """),
                    {
                        "document_id": document_id,
                        "chunk_index": index,
                        "content": chunk
                    }
                )

                chunk_id = result.lastrowid

                # Lấy vector tương ứng
                vector = vectors[vector_index].tolist()
                vector_index += 1

                # Lưu embedding dạng JSON
                connection.execute(
                    text("""
                        INSERT INTO embeddings
                        (chunk_id, embedding_model, dimensions, vector_data)
                        VALUES
                        (:chunk_id, :model, :dimensions, :vector_data)
                    """),
                    {
                        "chunk_id": chunk_id,
                        "model": MODEL_NAME,
                        "dimensions": len(vector),
                        "vector_data": json.dumps(vector)
                    }
                )

    print("Da luu du lieu thanh cong!")



# 8. Chương trình chính
if __name__ == "__main__":

    documents = load_documents()

    if not documents:
        raise RuntimeError("Khong tim thay tai lieu trong docs!")

    print("So tai lieu:", len(documents))

    # Hiển thị danh sách tài liệu và số chunk
    for document in documents:
        print(
            document["file_path"],
            "- So chunk:",
            len(document["chunks"])
        )

    # Tạo embedding
    vectors = create_embeddings(documents)

    print("So vector:", len(vectors))
    print("So chieu vector:", vectors.shape[1])

    # Lưu vào database
    save_to_database(documents, vectors)

