import time

from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.database import get_db
from app import models, schemas
from app.core.deps import get_current_user
from app.agents.graph import run_agent_turn

router = APIRouter(prefix="/api/chat", tags=["chat"])


@router.post("", response_model=schemas.ChatResponse)
def chat(payload: schemas.ChatRequest, db: Session = Depends(get_db),
          current_user: models.User = Depends(get_current_user)):

    # --- get or create conversation (this IS the conversation-memory feature) ---
    if payload.conversation_id:
        conv = db.query(models.Conversation).filter(
            models.Conversation.id == payload.conversation_id,
            models.Conversation.owner_id == current_user.id,
        ).first()
        if not conv:
            raise HTTPException(status_code=404, detail="Conversation not found")
    else:
        conv = models.Conversation(owner_id=current_user.id, title=payload.message[:60])
        db.add(conv)
        db.commit()
        db.refresh(conv)

    history = [{"role": m.role, "content": m.content} for m in conv.messages]

    # persist the user's turn
    user_msg = models.Message(conversation_id=conv.id, role="user", content=payload.message)
    db.add(user_msg)
    db.commit()

    # --- run the multi-agent graph ---
    start = time.perf_counter()
    result = run_agent_turn(
        query=payload.message,
        conversation_history=history,
        doc_ids=payload.document_ids,
    )
    latency_ms = (time.perf_counter() - start) * 1000

    answer = result.get("answer", "")
    citations = result.get("citations", [])
    trace = result.get("agent_trace", [])

    assistant_msg = models.Message(
        conversation_id=conv.id, role="assistant", content=answer,
        citations=citations, agent_trace=trace,
    )
    db.add(assistant_msg)
    db.commit()
    db.refresh(assistant_msg)

    return schemas.ChatResponse(
        conversation_id=conv.id,
        message_id=assistant_msg.id,
        answer=answer,
        citations=citations,
        agent_trace=trace,
    )


@router.get("/conversations", response_model=list[schemas.ConversationOut])
def list_conversations(db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    return db.query(models.Conversation).filter(models.Conversation.owner_id == current_user.id) \
        .order_by(models.Conversation.created_at.desc()).all()


@router.get("/conversations/{conv_id}/messages", response_model=list[schemas.MessageOut])
def get_messages(conv_id: str, db: Session = Depends(get_db), current_user: models.User = Depends(get_current_user)):
    conv = db.query(models.Conversation).filter(
        models.Conversation.id == conv_id, models.Conversation.owner_id == current_user.id
    ).first()
    if not conv:
        raise HTTPException(status_code=404, detail="Conversation not found")
    return conv.messages
