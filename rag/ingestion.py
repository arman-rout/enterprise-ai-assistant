import io
import json

from sqlalchemy.orm import Session

from database.models import Chunk, Document
from rag.embeddings import embed

SUPPORTED = (".txt", ".md", ".pdf", ".docx")


def extract_text(filename: str, data: bytes) -> str:
    name = filename.lower()
    if not name.endswith(SUPPORTED):
        raise ValueError(f"Unsupported file type. Use one of: {', '.join(SUPPORTED)}")
    try:
        if name.endswith(".pdf"):
            from pypdf import PdfReader

            return "\n".join(page.extract_text() or "" for page in PdfReader(io.BytesIO(data)).pages)
        if name.endswith(".docx"):
            from docx import Document as Docx

            return "\n".join(p.text for p in Docx(io.BytesIO(data)).paragraphs)
        return data.decode("utf-8")
    except Exception as exc:
        raise ValueError(f"Could not read the file: {exc}") from exc


def split_text(text: str, size: int = 120, overlap: int = 30) -> list[str]:
    if not 0 <= overlap < size:
        raise ValueError("overlap must be at least 0 and smaller than size")
    words = text.split()
    chunks = []
    for start in range(0, len(words), size - overlap):
        chunks.append(" ".join(words[start:start + size]))
        if start + size >= len(words):
            break
    return chunks


def ingest(db: Session, filename: str, data: bytes, access_level: str, username: str) -> tuple[Document, int]:
    chunks = split_text(extract_text(filename, data))
    if not chunks:
        raise ValueError("No readable text found in the file")
    document = Document(filename=filename, access_level=access_level, uploaded_by=username)
    db.add(document)
    db.flush()
    for content in chunks:
        db.add(Chunk(document_id=document.id, content=content, embedding=json.dumps(embed(content))))
    db.commit()
    return document, len(chunks)
