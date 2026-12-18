import pytest

from agents.supervisor import route


@pytest.mark.parametrize("message,agent", [
    ("How many employees are there?", "sql"),
    ("How many leaves do I have?", "hr"),
    ("How many leave days are allowed?", "hr"),
    ("My laptop is not working", "support"),
    ("Compare the leave and IT documents", "research"),
    ("Compare the leave policy and IT guide", "research"),
    ("Where is the cafeteria?", "rag"),
])
def test_route(message, agent):
    assert route(message) == agent
