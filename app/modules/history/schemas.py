from datetime import datetime
from pydantic import BaseModel, ConfigDict, Field


class SourceCitation(BaseModel):
    document: str
    page: int
    score: float = 1.0
    excerpt: str = ""


class QueryCreateRequest(BaseModel):
    question: str = Field(min_length=3, max_length=2000)


class QueryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    userid: int
    question: str
    answer: str
    sources: list[SourceCitation] = Field(default_factory=list)
    created_at: datetime


class HistoryItemResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    userid: int
    question: str
    answer: str
    created_at: datetime


class PaginatedHistoryResponse(BaseModel):
    items: list[HistoryItemResponse]
    total: int
    page: int
    size: int
    pages: int