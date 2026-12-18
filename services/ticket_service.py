from sqlalchemy.orm import Session

from database.models import Ticket, User

STAFF = ("support", "admin")


def create_ticket(db: Session, user: User, title: str, description: str, priority: str) -> Ticket:
    ticket = Ticket(title=title, description=description, priority=priority, created_by=user.username)
    db.add(ticket)
    db.commit()
    db.refresh(ticket)
    return ticket


def list_tickets(db: Session, user: User, own_only: bool = False) -> list[Ticket]:
    query = db.query(Ticket)
    if own_only or user.role not in STAFF:
        query = query.filter(Ticket.created_by == user.username)
    return query.order_by(Ticket.id).all()
