"""Answers data questions with fixed ORM queries. User text is never run as SQL."""
from sqlalchemy import func
from sqlalchemy.orm import Session

from database.models import Employee, Ticket, User


def run(db: Session, user: User, message: str) -> dict:
    text = message.lower()
    if "ticket" in text:
        query = db.query(Ticket.status, func.count(Ticket.id))
        if user.role not in ("support", "admin"):
            query = query.filter(Ticket.created_by == user.username)
        rows = query.group_by(Ticket.status).all()
        body = ", ".join(f"{status}: {count}" for status, count in rows) or "no tickets"
        return {"answer": f"Tickets by status - {body}", "sources": ["tickets table"]}

    if user.role not in ("hr", "admin"):
        return {"answer": "Employee statistics are available to HR and admin only.", "sources": []}

    if "salary" in text:
        rows = db.query(Employee.department, func.avg(Employee.salary)).group_by(Employee.department).all()
        body = ", ".join(f"{dept}: {avg:,.0f}" for dept, avg in rows)
        return {"answer": f"Average salary by department - {body or 'no data'}", "sources": ["employees table"]}

    rows = db.query(Employee.department, func.count(Employee.id)).group_by(Employee.department).all()
    total = sum(count for _, count in rows)
    body = ", ".join(f"{dept}: {count}" for dept, count in rows)
    return {"answer": f"Total employees: {total}. By department - {body or 'none'}", "sources": ["employees table"]}
