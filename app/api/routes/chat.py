from fastapi import APIRouter, Depends
from pydantic import BaseModel, Field
from sqlalchemy.orm import Session

from agents import supervisor
from database.connection import get_db
from database.models import User
from security.auth import current_user

router = APIRouter(prefix="/chat", tags=["chat"])


class ChatRequest(BaseModel):
    message: str = Field(min_length=1, max_length=2000)


@router.post("")
def chat(body: ChatRequest, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return supervisor.handle(db, user, body.message)
