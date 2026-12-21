
import json
import re
import time

import numpy as np
from sentence_transformers import SentenceTransformer
from sqlalchemy import text

from backend.database import engine


class KnowledgeBase:
    def __init__(
        self,
        k=3,
        min_score=0.75,
        model_name="intfloat/multilingual-e5-small"
    ):
        self.k = k
        self.min_score = min_score

        print("Đang nạp embedding model...")
        self.model = SentenceTransformer(model_name)

        # Chỉ tải dữ liệu từ TiDB một lần
        self._load_embeddings()

    def _load_embeddings(self):
        sql = text("""
            SELECT
                c.id AS chunk_id,
                c.content,
                d.title AS source,
                e.vector_data
            FROM chunks c
            JOIN documents d
                ON c.document_id = d.id
            JOIN embeddings e
                ON c.id = e.chunk_id
        """)

        start = time.perf_counter()

        with engine.connect() as connection:
            rows = connection.execute(sql).mappings().all()

        records = []

        for row in rows:
            vector_data = row["vector_data"]

            if isinstance(vector_data, str):
                vector_data = json.loads(vector_data)

            vector = np.asarray(
                vector_data,
                dtype=np.float32
            )

            if vector.ndim != 1:
                continue

            records.append({
                "chunk_id": row["chunk_id"],
                "source": row["source"],
                "content": row["content"],
                "vector": vector
            })

        if not records:
            self.records = []
            self.vectors = np.empty((0, 0), dtype=np.float32)
            print("Không tìm thấy embeddings trong TiDB.")
            return

        # Chỉ giữ các vector có cùng số chiều
        dimension = records[0]["vector"].shape[0]

        records = [
            r for r in records
            if r["vector"].shape[0] == dimension
        ]

        self.records = records

        # Gom tất cả vector thành một ma trận NumPy
        self.vectors = np.stack(
            [r["vector"] for r in records]
        )

        elapsed = time.perf_counter() - start

        print(
            f"Đã nạp {len(self.records)} embeddings "
            f"trong {elapsed:.2f} giây."
        )

    def refresh(self):
        """Gọi hàm này khi muốn tải lại dữ liệu mới từ TiDB."""
        self._load_embeddings()

    def search(self, query):
        if not self.records:
            return []

        # Tạo vector câu hỏi
        query_vector = self.model.encode(
            ["query: " + query],
            normalize_embeddings=True
        )[0].astype(np.float32)

        # So sánh toàn bộ vector cùng lúc
        scores = self.vectors @ query_vector

        # Lấy các vị trí có điểm cao nhất
        top_indices = np.argsort(scores)[::-1]

        results = []
        seen_contents = set()

        for index in top_indices:
            score = float(scores[index])

            if score < self.min_score:
                break

            record = self.records[index]

            # Loại bỏ chunk trùng hoàn toàn
            normalized = re.sub(
                r"\s+",
                " ",
                record["content"].strip().lower()
            )

            if normalized in seen_contents:
                continue

            seen_contents.add(normalized)

            results.append((score, record["source"], record["content"]))

            print(
                f"\n[RAG] Score: {score:.4f}"
                f"\n[RAG] Chunk ID: {record['chunk_id']}"
                f"\n[RAG] Source: {record['source']}"
                f"\n[RAG] Content:\n{record['content']}\n"
            )

            if len(results) >= self.k:
                break

        return results


if __name__ == "__main__":
    print("Đang khởi tạo hệ thống RAG...")

    kb = KnowledgeBase()

    query = "Ping được 8.8.8.8 nhưng không vào được Google"

    print("\nCâu hỏi:", query)
    print("\nCác tài liệu tìm được:\n")

    hits = kb.search(query)

    for score, source, content in hits:
        print(f"[{score:.4f}] {source}")
        print(content)
        print("-" * 50)
