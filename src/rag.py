import hashlib
import json
import os
import numpy as np
from sentence_transformers import SentenceTransformer
from loaders import load_file, SUPPORTED

BASE = os.path.dirname(__file__)
DOCS_DIR = os.path.join(BASE, "..", "docs")
CACHE_DIR = os.path.join(BASE, "..", ".cache")
MODEL_NAME = "intfloat/multilingual-e5-small"


def list_files(folder):
    paths = []
    for root, _, files in os.walk(folder):
        for fn in files:
            if os.path.splitext(fn)[1].lower() in SUPPORTED:
                paths.append(os.path.join(root, fn))
    return sorted(paths)


def signature(paths, chunk_size, overlap):
    """Dấu vân tay của bộ tài liệu: đổi file hoặc tham số thì cache hết hiệu lực."""
    h = hashlib.md5(f"{MODEL_NAME}|{chunk_size}|{overlap}".encode())
    for p in paths:
        st = os.stat(p)
        h.update(f"{p}|{st.st_size}|{int(st.st_mtime)}".encode())
    return h.hexdigest()


def split_text(text, size, overlap):
    """Cắt theo đoạn văn; đoạn quá dài (thường gặp ở PDF) thì cắt cửa sổ trượt."""
    text = text.replace("\r", "")
    paragraphs = [p.strip() for p in text.split("\n\n") if p.strip()]
    pieces = []
    for p in paragraphs:
        if len(p) <= size:
            pieces.append(p)
        else:
            step = size - overlap
            for i in range(0, len(p), step):
                pieces.append(p[i:i + size])

    chunks, current = [], ""
    for p in pieces:
        if current and len(current) + len(p) > size:
            chunks.append(current)
            current = current[-overlap:] + "\n" + p
        else:
            current = (current + "\n\n" + p).strip()
    if current:
        chunks.append(current)
    return chunks


class KnowledgeBase:
    def __init__(self, folder=DOCS_DIR, chunk_size=700, overlap=100):
        paths = list_files(folder)
        if not paths:
            raise RuntimeError(f"Không tìm thấy tài liệu nào trong {folder}")

        os.makedirs(CACHE_DIR, exist_ok=True)
        meta_path = os.path.join(CACHE_DIR, "index.json")
        vec_path = os.path.join(CACHE_DIR, "vectors.npy")
        sig = signature(paths, chunk_size, overlap)

        self.model = SentenceTransformer(MODEL_NAME)

        if os.path.exists(meta_path) and os.path.exists(vec_path):
            with open(meta_path, encoding="utf-8") as f:
                meta = json.load(f)
            if meta.get("signature") == sig:
                self.chunks = [tuple(c) for c in meta["chunks"]]
                self.vectors = np.load(vec_path)
                print(f"Đã nạp cache: {len(self.chunks)} đoạn.")
                return

        print("Đang đọc và lập chỉ mục tài liệu (lần đầu sẽ lâu hơn)...")
        self.chunks = []
        for path in paths:
            for source, text in load_file(path):
                for piece in split_text(text, chunk_size, overlap):
                    self.chunks.append((source, piece))

        if not self.chunks:
            raise RuntimeError("Đọc được file nhưng không có nội dung chữ. PDF có thể là ảnh quét, cần OCR.")

        texts = ["passage: " + c[1] for c in self.chunks]
        self.vectors = self.model.encode(texts, normalize_embeddings=True, show_progress_bar=True)

        np.save(vec_path, self.vectors)
        with open(meta_path, "w", encoding="utf-8") as f:
            json.dump({"signature": sig, "chunks": self.chunks}, f, ensure_ascii=False)
        print(f"Đã lập chỉ mục {len(self.chunks)} đoạn từ {len(paths)} file.")

    def search(self, query, k=4, min_score=0.3):
        q = self.model.encode(["query: " + query], normalize_embeddings=True)[0]
        scores = self.vectors @ q
        top = np.argsort(scores)[::-1][:k]
        return [(float(scores[i]), *self.chunks[i]) for i in top if scores[i] >= min_score]


if __name__ == "__main__":
    kb = KnowledgeBase()
    while True:
        q = input("\nThử tìm (exit để thoát): ").strip()
        if q.lower() in {"exit", "quit"}:
            break
        for score, src, text in kb.search(q):
            print(f"\n[{score:.2f}] {src}\n{text[:300]}...")