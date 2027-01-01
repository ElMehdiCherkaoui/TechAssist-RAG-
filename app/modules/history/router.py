from fastapi import APIRouter, Depends, Query as QueryParam
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.modules.auth.dependencies import get_current_active_user
from app.modules.auth.models import User
from app.modules.history.models import Query
from app.modules.history.schemas import (
    HistoryItemResponse,
    PaginatedHistoryResponse,
    QueryCreateRequest,
    QueryResponse,
)
from app.modules.history.service import HistoryService
from app.modules.rag.service import RAGService

router = APIRouter(tags=["Queries & History"])


def get_rag_service():
    return RAGService()


@router.post("/query", response_model=QueryResponse)
def ask_assistant(
    payload: QueryCreateRequest,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
    rag_service: RAGService = Depends(get_rag_service),
):
    return HistoryService(db, rag_service).ask_and_record(
        userid=current_user.id, question=payload.question
    )


@router.get("/history", response_model=PaginatedHistoryResponse)
def list_history(
    page: int = QueryParam(1, ge=1),
    size: int = QueryParam(10, ge=1, le=100),
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
) :
    return HistoryService(db).get_user_history(userid=current_user.id, page=page, size=size)


@router.get("/history/{query_id}", response_model=HistoryItemResponse)
def get_history_detail(
    query_id: int,
    db: Session = Depends(get_db),
    current_user: User = Depends(get_current_active_user),
):
    return HistoryService(db).get_user_query_detail(userid=current_user.id, query_id=query_id)