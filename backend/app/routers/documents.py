import os
import shutil
import uuid

from fastapi import APIRouter, Depends, UploadFile, File, HTTPException, BackgroundTasks
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas
from app.core.config import settings
from app.core.deps import get_current_user
from app.services.pdf_processor import extract_pdf
from app.services.vector_store import upsert_chunks, delete_document as vs_delete_document

router = APIRouter(prefix="/api/documents", tags=["documents"])

os.makedirs(settings.UPLOAD_DIR, exist_ok=True)


def _process_pdf_background(doc_id: str, path: str, db_url: str):
    """Runs in a background task so upload requests return immediately."""
    from app.database import SessionLocal
    db = SessionLocal()
    try:
        doc = db.query(models.Document).filter(models.Document.id == doc_id).first()
        if not doc:
            return
        try:
            extracted = extract_pdf(path)
            n_chunks = upsert_chunks(doc_id=doc_id, title=extracted.title or doc.filename,
                                      source=doc.filename, chunks=extracted.chunks)
            doc.num_pages = extracted.num_pages
            doc.num_chunks = n_chunks
            doc.title = extracted.title or doc.filename
            doc.status = models.DocumentStatus.ready
        except Exception as e:  # noqa: BLE001
            doc.status = models.DocumentStatus.failed
            doc.error_message = str(e)
        db.commit()
    finally:
        db.close()


@router.post("/upload", response_model=schemas.DocumentOut)
async def upload_document(
    background_tasks: BackgroundTasks,
    file: UploadFile = File(...),
    db: Session = Depends(get_db),
    current_user: models.User = Depends(get_current_user),
):
    if not file.filename.lower().endswith(".pdf"):
        raise HTTPException(status_code=400, detail="Only PDF files are supported")

    doc = models.Document(
        owner_id=current_user.id,
        filename=file.filename,
        source_type="pdf",
        status=models.DocumentStatus.processing,
    )
    db.add(doc)
    db.commit()
    db.refresh(doc)

    save_path = os.path.join(settings.UPLOAD_DIR, f"{doc.id}_{file.filename}")
    with open(save_path, "wb") as f:
        shutil.copyfileobj(file.file, f)

    background_tasks.add_task(_process_pdf_background, doc.id, save_path, settings.DATABASE_URL)

    return doc


@router.get("", response_model=list[schemas.DocumentOut])
def list_documents(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return db.query(models.Document).filter(models.Document.owner_id == current_user.id) \
        .order_by(models.Document.created_at.desc()).all()


@router.get("/{doc_id}", response_model=schemas.DocumentOut)
def get_document(doc_id: str, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    doc = db.query(models.Document).filter(models.Document.id == doc_id, models.Document.owner_id == current_user.id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    return doc


@router.delete("/{doc_id}", status_code=204)
def delete_document(doc_id: str, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    doc = db.query(models.Document).filter(models.Document.id == doc_id, models.Document.owner_id == current_user.id).first()
    if not doc:
        raise HTTPException(status_code=404, detail="Document not found")
    vs_delete_document(doc_id)
    db.delete(doc)
    db.commit()
    return None
