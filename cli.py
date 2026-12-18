"""Console chat. Shares the database with the REST API, so both can run together."""
from getpass import getpass

from agents import supervisor
from database.connection import SessionLocal
from database.models import User
from security.auth import verify_password
from services.seed_service import initialise


def main() -> None:
    initialise()
    username = input("Username: admin ").strip()
    password = getpass("Password:Admin@123 ")
    with SessionLocal() as db:
        user = db.query(User).filter(User.username == username).first()
        if user is None or not verify_password(password, user.password_hash):
            print("Wrong username or password")
            return
        print(f"Logged in as {user.username} ({user.role}). Type 'exit' to quit.")
        while True:
            message = input("\nYou: ").strip()
            if message.lower() == "exit":
                break
            if not message:
                continue
            reply = supervisor.handle(db, user, message)
            print(f"[{reply['agent']}] {reply['answer']}")
            if reply["sources"]:
                print("Sources:", ", ".join(reply["sources"]))


if __name__ == "__main__":
    main()
