"""Picks which agent handles a message."""
import re

from sqlalchemy.orm import Session

from agents import hr_agent, rag_agent, research_agent, sql_agent, support_agent
from database.models import User

# Order matters: the first matching rule wins
RULES = [
    ("sql", r"\b(how many|count|average|total|statistics|headcount)\b"),
    ("support", r"\b(tickets?|not working|broken|error|crash(ed|ing)?|laptop|vpn|password|printer)\b"),
    ("hr", r"\b(leaves?|salary|payroll|holidays?|hr|designation|department|attendance)\b"),
]
AGENTS = {
    "sql": sql_agent,
    "research": research_agent,
    "support": support_agent,
    "hr": hr_agent,
    "rag": rag_agent,
}


def route(message: str) -> str:
    text = message.lower()
    # "how many leaves do I have" is a personal HR question, not a statistics one
    if re.search(r"\b(do i|i have|my)\b", text) and re.search(r"\b(leaves?|salary|balance)\b", text):
        return "hr"
    if re.search(r"\b(research|compare|summari[sz]e|analy[sz]e)\b", text):
        return "research"
    # "how many leave days are allowed" is a policy question
    if re.search(r"\b(policy|allowed|entitled)\b", text):
        return "hr"
    for name, pattern in RULES:
        if re.search(pattern, text):
            return name
    return "rag"


def handle(db: Session, user: User, message: str) -> dict:
    name = route(message)
    return {"agent": name, **AGENTS[name].run(db, user, message)}
