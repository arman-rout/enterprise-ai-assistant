from sqlalchemy.orm import Session

from agents import rag_agent
from database.models import User
from services import ticket_service

RAISE_WORDS = ("raise", "create", "open a", "log a", "not working", "broken", "error", "crash", "cannot", "can't")
URGENT_WORDS = ("urgent", "down", "critical", "immediately")


def run(db: Session, user: User, message: str) -> dict:
    text = message.lower()
    if "my tickets" in text or "ticket status" in text:
        tickets = ticket_service.list_tickets(db, user, own_only=True)
        body = "; ".join(f"#{t.id} {t.title} ({t.status})" for t in tickets) or "You have no tickets."
        return {"answer": body, "sources": ["tickets table"]}
    if any(word in text for word in RAISE_WORDS):
        priority = "high" if any(word in text for word in URGENT_WORDS) else "medium"
        ticket = ticket_service.create_ticket(db, user, message[:150], message, priority)
        return {"answer": f"Ticket #{ticket.id} created with {priority} priority.", "sources": ["tickets table"]}
    return rag_agent.run(db, user, message)
