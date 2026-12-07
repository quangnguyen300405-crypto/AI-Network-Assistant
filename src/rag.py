import glob
import os
import numpy as np
from sentence_transformers import SentenceTransformer

DOCS_DIR = os.path.join(os.path.dirname(__file__), "..", "docs")


class KnowledgeBase:
    def __init__(self, folder=DOCS_DIR, chunk_size=700, overlap=100):
        self.model = SentenceTransformer("intfloat/multilingual-e5-small")
        self.chunks = []  # danh sách (tên_file, nội_dung)

        paths = glob.glob(os.path.join(folder, "*.md")) + glob.glob(os.path.join(folder, "*.txt"))
        for path in paths:
            with open(path, encoding="utf-8") as f:
                text = f.read()
            for piece in self._split(text, chunk_size, overlap):
                self.chunks.append((os.path.basename(path), piece))

        if not self.chunks:
            raise RuntimeError(f"Không tìm thấy tài liệu trong {folder}")

        texts = ["passage: " + c[1] for c in self.chunks]
        self.vectors = self.model.encode(texts, normalize_embeddings=True)

    @staticmethod
    def _split(text, size, overlap):
        paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
        chunks, current = [], ""
        for p in paragraphs:
            if current and len(current) + len(p) > size:
                chunks.append(current)
                current = current[-overlap:] + "\n" + p
            else:
                current = (current + "\n\n" + p).strip()
        if current:
            chunks.append(current)
        return chunks

    def search(self, query, k=4, min_score=0.3):
        q = self.model.encode(["query: " + query], normalize_embeddings=True)[0]
        scores = self.vectors @ q  # cosine similarity (vector đã chuẩn hóa)
        top = np.argsort(scores)[::-1][:k]
        return [(float(scores[i]), *self.chunks[i]) for i in top if scores[i] >= min_score]


if __name__ == "__main__":
    kb = KnowledgeBase()
    print(f"Đã lập chỉ mục {len(kb.chunks)} đoạn.\n")
    query = "ping được 8.8.8.8 nhưng không vào được google.com"
    for score, src, text in kb.search(query):
        print(f"[{score:.2f}] {src}: {text[:120]}...\n")