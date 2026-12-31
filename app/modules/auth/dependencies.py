from fastapi import Depends
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from sqlalchemy.orm import Session

from app.core.database import get_db
from app.core.exceptions import AuthenticationError, InactiveUserError
from app.core.security import decode_access_token
from app.modules.auth.models import User
from app.modules.auth.repository import UserRepository

bearer_scheme = HTTPBearer(auto_error=False)


def get_current_user(
    credentials: HTTPAuthorizationCredentials | None = Depends(bearer_scheme),
    db: Session = Depends(get_db)
):
    if credentials is None or not credentials.credentials:
        raise AuthenticationError("Missing authentication token")

    subject = decode_access_token(credentials.credentials)
    try:
        user_id = int(subject)
    except ValueError as exc:
        raise AuthenticationError("Invalid token subject") from exc

    user = UserRepository(db).get_by_id(user_id)
    if user is None:
        raise AuthenticationError("User not found")
    return user


def get_current_active_user(current_user: User = Depends(get_current_user)):
    if not current_user.isactive:
        raise InactiveUserError("Inactive user account")
    return current_user