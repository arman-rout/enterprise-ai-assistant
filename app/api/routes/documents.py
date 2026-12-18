from typing import Literal

from fastapi import APIRouter, Depends, File, Form, HTTPException, UploadFile
from sqlalchemy.orm import Session

from app.config import settings
from database.connection import get_db
from database.models import Chunk, Document, User
from rag.ingestion import ingest
from security.auth import current_user
from security.permissions import allowed_levels, require_roles

router = APIRouter(prefix="/documents", tags=["documents"])


@router.post("", status_code=201)
def upload(
    file: UploadFile = File(...),
    access_level: Literal["employee", "support", "hr", "admin"] = Form("employee"),
    user: User = Depends(require_roles("admin", "hr")),
    db: Session = Depends(get_db),
):
    if access_level not in allowed_levels(user.role):
        raise HTTPException(403, "You cannot upload at this access level")
    limit = settings.max_upload_mb * 1024 * 1024
    data = file.file.read(limit + 1)
    if len(data) > limit:
        raise HTTPException(413, "File is too large")
    try:
        document, count = ingest(db, file.filename or "upload.txt", data, access_level, user.username)
    except ValueError as exc:
        raise HTTPException(400, str(exc))
    return {"id": document.id, "filename": document.filename, "chunks": count}


@router.get("")
def list_documents(user: User = Depends(current_user), db: Session = Depends(get_db)):
    docs = db.query(Document).filter(Document.access_level.in_(allowed_levels(user.role))).all()
    return [{"id": d.id, "filename": d.filename, "access_level": d.access_level} for d in docs]


@router.delete("/{document_id}", status_code=204)
def delete(document_id: int, user: User = Depends(require_roles("admin")), db: Session = Depends(get_db)):
    document = db.get(Document, document_id)
    if document is None:
        raise HTTPException(404, "Document not found")
    db.query(Chunk).filter(Chunk.document_id == document_id).delete()
    db.delete(document)
    db.commit()
