from fastapi import APIRouter, Depends
from sqlalchemy import func
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas
from app.core.deps import get_current_admin

router = APIRouter(prefix="/api/admin", tags=["admin"])


@router.get("/stats", response_model=schemas.AdminStats)
def get_stats(db: Session = Depends(get_db), _admin: models.User = Depends(get_current_admin)):
    total_users = db.query(func.count(models.User.id)).scalar()
    total_documents = db.query(func.count(models.Document.id)).scalar()
    total_conversations = db.query(func.count(models.Conversation.id)).scalar()
    total_messages = db.query(func.count(models.Message.id)).scalar()

    status_rows = db.query(models.Document.status, func.count(models.Document.id)) \
        .group_by(models.Document.status).all()
    documents_by_status = {status.value: count for status, count in status_rows}

    return schemas.AdminStats(
        total_users=total_users,
        total_documents=total_documents,
        total_conversations=total_conversations,
        total_messages=total_messages,
        documents_by_status=documents_by_status,
    )


@router.get("/users", response_model=list[schemas.UserOut])
def list_users(db: Session = Depends(get_db), _admin: models.User = Depends(get_current_admin)):
    return db.query(models.User).order_by(models.User.created_at.desc()).all()


@router.get("/evaluations")
def list_evaluations(db: Session = Depends(get_db), _admin: models.User = Depends(get_current_admin)):
    runs = db.query(models.EvaluationRun).order_by(models.EvaluationRun.created_at.desc()).limit(50).all()
    return [
        {"id": r.id, "name": r.name, "metrics": r.metrics, "num_examples": r.num_examples,
         "created_at": r.created_at}
        for r in runs
    ]
