from sqlalchemy.orm import Session

from app.core.exceptions import AuthenticationError, ConflictError, InactiveUserError
from app.core.security import create_access_token, hash_password, verify_password
from app.modules.auth.models import User
from app.modules.auth.repository import UserRepository
from app.modules.auth.schemas import TokenResponse, UserLoginRequest, UserRegisterRequest


class AuthService:
    def __init__(self, db: Session):
        self.repo = UserRepository(db)

    def register(self, payload: UserRegisterRequest):
        existing = self.repo.get_by_email(payload.email)
        if existing:
            raise ConflictError("Email is already registered")
        hashed = hash_password(payload.password)
        return self.repo.create(email=payload.email, hashed_password=hashed)

    def login(self, payload: UserLoginRequest):
        user = self.repo.get_by_email(payload.email)
        if not user or not verify_password(payload.password, user.hashedpassword):
            raise AuthenticationError("Invalid email or password")
        if not user.isactive:
            raise InactiveUserError("User account is inactive")

        token = create_access_token(subject=str(user.id))
        return TokenResponse(access_token=token)