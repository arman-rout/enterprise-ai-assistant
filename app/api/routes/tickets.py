from datetime import datetime
from typing import Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy.orm import Session

from database.connection import get_db
from database.models import Ticket, User
from security.auth import current_user
from security.permissions import require_roles
from services import ticket_service

router = APIRouter(prefix="/tickets", tags=["tickets"])


class TicketIn(BaseModel):
    title: str = Field(min_length=3, max_length=150)
    description: str = Field(min_length=3, max_length=2000)
    priority: Literal["low", "medium", "high"] = "medium"


class StatusIn(BaseModel):
    status: Literal["open", "in_progress", "closed"]


class TicketOut(TicketIn):
    model_config = ConfigDict(from_attributes=True)
    id: int
    status: str
    created_by: str
    created_at: datetime


@router.post("", response_model=TicketOut, status_code=201)
def create(body: TicketIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    return ticket_service.create_ticket(db, user, body.title, body.description, body.priority)


@router.get("", response_model=list[TicketOut])
def list_all(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return ticket_service.list_tickets(db, user)


@router.patch("/{ticket_id}", response_model=TicketOut)
def set_status(ticket_id: int, body: StatusIn,
               user: User = Depends(require_roles("support", "admin")), db: Session = Depends(get_db)):
    ticket = db.get(Ticket, ticket_id)
    if ticket is None:
        raise HTTPException(404, "Ticket not found")
    ticket.status = body.status
    db.commit()
    return ticket
