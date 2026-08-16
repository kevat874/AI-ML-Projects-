from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas
from app.core.deps import get_current_user

router = APIRouter(prefix="/api/reports", tags=["reports"])


@router.post("", response_model=schemas.ReportOut)
def generate_report(payload: schemas.ReportRequest, db: Session = Depends(get_db),
                     current_user: models.User = Depends(get_current_user)):
    history = []
    if payload.conversation_id:
        conv = db.query(models.Conversation).filter(
            models.Conversation.id == payload.conversation_id,
            models.Conversation.owner_id == current_user.id,
        ).first()
        if conv:
            history = [{"role": m.role, "content": m.content} for m in conv.messages]

    # Call retrieval + report agent directly (bypassing the planner) since this
    # endpoint is an explicit "generate a report" action from the UI -- the
    # intent is already known, no need to classify it.
    forced_query = f"Write a {payload.report_type.replace('_', ' ')} report on: {payload.topic}"
    from app.agents.report_agent import report_node
    from app.agents.retrieval_agent import retrieval_node
    state = {
        "query": forced_query,
        "conversation_history": history,
        "doc_ids": payload.document_ids,
        "retrieved_chunks": [],
        "web_results": [],
        "citations": [],
        "agent_trace": [],
    }
    state = retrieval_node(state)
    state = report_node(state)

    report = models.Report(
        owner_id=current_user.id,
        conversation_id=payload.conversation_id,
        title=payload.topic,
        content_markdown=state["answer"],
        citations=state["citations"],
    )
    db.add(report)
    db.commit()
    db.refresh(report)
    return report


@router.get("", response_model=list[schemas.ReportOut])
def list_reports(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return db.query(models.Report).filter(models.Report.owner_id == current_user.id) \
        .order_by(models.Report.created_at.desc()).all()


@router.get("/{report_id}", response_model=schemas.ReportOut)
def get_report(report_id: str, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    report = db.query(models.Report).filter(
        models.Report.id == report_id, models.Report.owner_id == current_user.id
    ).first()
    if not report:
        raise HTTPException(status_code=404, detail="Report not found")
    return report
