from sqlalchemy.orm import Session

from agents import rag_agent
from database.models import Employee, User


def run(db: Session, user: User, message: str) -> dict:
    text = message.lower()
    personal = "my " in text or "i have" in text or "do i" in text
    if personal and any(w in text for w in ("balance", "salary", "leaves", "designation", "department")):
        me = db.query(Employee).filter(Employee.username == user.username).first()
        if me is None:
            return {"answer": "No employee record is linked to your account.", "sources": []}
        if "salary" in text:
            answer = f"Your salary is {me.salary:,.0f}."
        elif "leave" in text or "balance" in text:
            answer = f"You have {me.leave_balance} leave days remaining."
        else:
            answer = f"You are a {me.designation} in {me.department}."
        return {"answer": answer, "sources": ["employees table"]}
    return rag_agent.run(db, user, message)
