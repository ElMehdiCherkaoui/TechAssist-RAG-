import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import StaticPool

import app.main as main_module
from app.core.database import Base, get_db
from app.main import app
from app.modules.history.router import get_rag_service
from app.modules.history.schemas import SourceCitation

TEST_DB_URL = "sqlite://"
engine = create_engine(
    TEST_DB_URL,
    connect_args={"check_same_thread": False},
    poolclass=StaticPool,
)
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class FakeRAGService:
    def ask(self, question: str):
        return (
            f"Resolved step-by-step for: {question}",
            [
                SourceCitation(
                    document="The_IT_Support_Handbook.pdf",
                    page=42,
                    score=0.92,
                    excerpt="Check network cable, IP configuration, and DNS resolution.",
                )
            ],
        )


@pytest.fixture()
def db_session():
    Base.metadata.create_all(bind=engine)
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()
        Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db_session: Session, monkeypatch):
    monkeypatch.setattr(main_module, "engine", engine)

    def override_get_db():
        try:
            yield db_session
        finally:
            pass

    app.dependency_overrides[get_db] = override_get_db
    app.dependency_overrides[get_rag_service] = lambda: FakeRAGService()

    with TestClient(app) as test_client:
        yield test_client

    app.dependency_overrides.clear()