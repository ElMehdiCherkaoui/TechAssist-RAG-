import math
from sqlalchemy.orm import Session

from app.core.exceptions import ResourceNotFoundError
from app.modules.history.models import Query
from app.modules.history.repository import QueryRepository
from app.modules.history.schemas import (
    HistoryItemResponse,
    PaginatedHistoryResponse,
    QueryResponse,
)
from app.modules.rag.service import RAGService


class HistoryService:
    def __init__(self, db: Session, rag_service: RAGService | None = None):
        self.repo = QueryRepository(db)
        self.rag_service = rag_service or RAGService()

    def ask_and_record(self, userid: int, question: str):
        answer_text, sources = self.rag_service.ask(question)
        saved = self.repo.create(userid=userid, question=question, answer=answer_text)
        return QueryResponse(
            id=saved.id,
            userid=saved.userid,
            question=saved.question,
            answer=saved.answer,
            sources=sources,
            created_at=saved.created_at,
        )

    def get_user_history(
        self, userid: int, page: int = 1, size: int = 10
    ):
        skip = (page - 1) * size
        items, total = self.repo.list_by_user(userid=userid, skip=skip, limit=size)
        pages = math.ceil(total / size) if total > 0 else 0
        return PaginatedHistoryResponse(
            items=[HistoryItemResponse.model_validate(item) for item in items],
            total=total,
            page=page,
            size=size,
            pages=pages,
        )

    def get_user_query_detail(self, userid: int, query_id: int):
        record = self.repo.get_by_id_and_user(query_id=query_id, userid=userid)
        if not record:
            raise ResourceNotFoundError(f"Query {query_id} not found")
        return record