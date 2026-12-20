import os
from pypdf import PdfReader
from docx import Document
from pptx import Presentation

SUPPORTED = {".pdf", ".docx", ".pptx", ".md", ".txt"}


def load_file(path):
    """Trả về danh sách (nhãn_nguồn, văn_bản). Nhãn có số trang/slide để dẫn nguồn."""
    ext = os.path.splitext(path)[1].lower()
    name = os.path.basename(path)
    out = []

    if ext in (".md", ".txt"):
        with open(path, encoding="utf-8") as f:
            out.append((name, f.read()))

    elif ext == ".pdf":
        reader = PdfReader(path)
        for i, page in enumerate(reader.pages, 1):
            text = (page.extract_text() or "").strip()
            if text:
                out.append((f"{name} (trang {i})", text))

    elif ext == ".docx":
        doc = Document(path)
        text = "\n\n".join(p.text.strip() for p in doc.paragraphs if p.text.strip())
        for table in doc.tables:
            for row in table.rows:
                cells = [c.text.strip() for c in row.cells if c.text.strip()]
                if cells:
                    text += "\n" + " | ".join(cells)
        if text:
            out.append((name, text))

    elif ext == ".pptx":
        prs = Presentation(path)
        for i, slide in enumerate(prs.slides, 1):
            parts = [
                shape.text_frame.text.strip()
                for shape in slide.shapes
                if shape.has_text_frame and shape.text_frame.text.strip()
            ]
            if parts:
                out.append((f"{name} (slide {i})", "\n".join(parts)))

    return out


def report_skipped(folder):
    """In ra các file trong docs/ không được hỗ trợ để người dùng biết."""
    for root, _, files in os.walk(folder):
        for fn in files:
            ext = os.path.splitext(fn)[1].lower()
            if ext not in SUPPORTED:
                hint = " -> hãy lưu lại thành .docx" if ext == ".doc" else ""
                print(f"[Bỏ qua] {os.path.join(root, fn)} (định dạng {ext} chưa hỗ trợ){hint}")