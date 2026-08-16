from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.core.config import settings
from app.database import Base, engine
from app.routers import auth, documents, chat, reports, admin

app = FastAPI(
    title=settings.APP_NAME,
    description="Multi-agent research assistant: web search, PDF ingestion, "
                 "RAG over a hybrid vector+keyword index, summarization, "
                 "comparison, report generation, and cited Q&A.",
    version="1.0.0",
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(documents.router)
app.include_router(chat.router)
app.include_router(reports.router)
app.include_router(admin.router)


@app.on_event("startup")
def on_startup():
    # For a portfolio/demo build, create tables directly from the models.
    # In a real production deploy, replace this with Alembic migrations
    # (see backend/README section "Migrations").
    Base.metadata.create_all(bind=engine)


@app.get("/api/health")
def health():
    return {"status": "ok", "app": settings.APP_NAME, "env": settings.ENV}
