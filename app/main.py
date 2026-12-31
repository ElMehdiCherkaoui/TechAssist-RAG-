from fastapi import FastAPI

from app.core.config import get_settings
from app.core.database import Base, engine
from app.core.exceptions import register_exception_handlers
from app.modules.auth import models as _auth_models  
from app.modules.auth.router import router as auth_router
from app.modules.health.router import router as health_router
from app.modules.history import models as _history_models 
from app.modules.history.router import router as history_router

settings = get_settings()

app = FastAPI(
    title=settings.APP_NAME,
    version="1.0.0",
)

register_exception_handlers(app)

app.include_router(health_router)
app.include_router(auth_router)
app.include_router(history_router)


@app.on_event("startup")
def on_startup() -> None:
    Base.metadata.create_all(bind=engine)