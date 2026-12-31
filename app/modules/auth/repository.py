from sqlalchemy import select
from sqlalchemy.orm import Session

from app.modules.auth.models import User


class UserRepository:
    def __init__(self, db: Session):
        self.db = db

    def get_by_email(self, email: str):
        stmt = select(User).where(User.email == email)
        return self.db.scalar(stmt)

    def get_by_id(self, user_id: int):
        stmt = select(User).where(User.id == user_id)
        return self.db.scalar(stmt)

    def create(self, email: str, hashed_password: str):
        user = User(email=email, hashedpassword=hashed_password, isactive=True)
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user