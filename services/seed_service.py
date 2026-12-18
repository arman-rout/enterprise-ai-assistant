from app.config import settings
from database.connection import Base, SessionLocal, engine
from database.models import Document, Employee, User
from rag.ingestion import ingest
from security.auth import hash_password

SAMPLE_DOCS = [
    ("leave_policy.txt", "employee",
     "Leave policy: every employee is allowed 20 paid leave days per year. "
     "Apply for leave at least three days in advance. Unused leave up to 5 days carries forward."),
    ("it_guide.txt", "employee",
     "IT guide: to reset your VPN password, open the self service portal and choose Reset Password. "
     "Restart the laptop before raising a ticket."),
    ("salary_bands.txt", "hr",
     "Confidential salary bands: Engineer band from 600000 to 1200000. Manager band from 1500000 to 2500000."),
]


def initialise() -> None:
    """Create tables and add demo data once."""
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        if db.query(User).count() == 0:
            db.add(User(username="admin", password_hash=hash_password(settings.admin_password), role="admin"))
            for name, role in (("hruser", "hr"), ("support", "support"), ("arjun", "employee")):
                db.add(User(username=name, password_hash=hash_password("Pass@123"), role=role))
            db.add(Employee(name="Arjun Rao", email="arjun@example.com", department="Engineering",
                            designation="Software Engineer", salary=900000, leave_balance=14, username="arjun"))
            db.add(Employee(name="Meera Iyer", email="meera@example.com", department="HR",
                            designation="HR Manager", salary=1600000, leave_balance=18, username="hruser"))
            db.commit()
        if db.query(Document).count() == 0:
            for filename, level, text in SAMPLE_DOCS:
                ingest(db, filename, text.encode(), level, "admin")
