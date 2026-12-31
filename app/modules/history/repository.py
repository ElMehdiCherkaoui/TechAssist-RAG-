from sqlalchemy import func, select
from sqlalchemy.orm import Session

from app.modules.history.models import Query


class QueryRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, userid: int, question: str, answer: str) -> Query:
        record = Query(userid=userid, question=question, answer=answer)
        self.db.add(record)
        self.db.commit()
        self.db.refresh(record)
        return record

    def list_by_user(self, userid: int, skip: int, limit: int):
        total = self.db.scalar(
            select(func.count()).select_from(Query).where(Query.userid == userid)
        ) or 0

        stmt = (
            select(Query)
            .where(Query.userid == userid)
            .order_by(Query.created_at.desc(), Query.id.desc())
            .offset(skip)
            .limit(limit)
        )
        items = list(self.db.scalars(stmt).all())
        return items, total

    def get_by_id_and_user(self, query_id: int, userid: int):
        stmt = select(Query).where(Query.id == query_id, Query.userid == userid)
        return self.db.scalar(stmt)