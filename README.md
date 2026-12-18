# Enterprise AI Assistant

FastAPI multi-agent assistant: a supervisor routes each message to the HR, support, SQL,
research or document (RAG) agent. Role-based access control with JWT.
Runs offline; add an OpenAI-compatible key in `.env` for written answers.

Offline mode is keyword based: routing uses rules, search uses a hashed bag of words,
and the answer is the best matching passage.

## Setup (Python 3.10+)

    python -m venv venv
    venv\Scripts\activate          (Linux/Mac: source venv/bin/activate)
    pip install -r requirements.txt
    copy .env.example .env         (Linux/Mac: cp .env.example .env)
    python -m uvicorn app.main:app --reload

Console version (run from the project folder, can run alongside the API): `python cli.py`
Tests: `python -m pytest`

## PostgreSQL with pgAdmin (optional)
1. In pgAdmin, right-click **Databases > Create > Database**, name it `enterprise_ai`.
2. In `.env` set `DATABASE_URL=postgresql+psycopg2://postgres:yourpassword@localhost:5432/enterprise_ai`
3. Start the app. Tables and demo data are created automatically.

## Eclipse
Install **PyDev** (Help > Eclipse Marketplace), unzip the project, then
File > Open Projects from File System > select the folder. Right-click > PyDev > Set as PyDev Project,
and set the interpreter to the one inside `venv`. This is a Python project, so Maven is not used.

## Demo users
| Username | Password | Role |
|---|---|---|
| admin | Admin@123 | admin |
| hruser | Pass@123 | hr |
| support | Pass@123 | support |
| arjun | Pass@123 | employee |

Demo only: change these and `SECRET_KEY` before any real deployment.

## Browser URLs
- http://localhost:8000/
- http://localhost:8000/health
- http://localhost:8000/docs (try every endpoint here; click **Authorize** and paste the token)

Other GET endpoints need a token, so use Postman or `/docs`.

## Postman endpoints
Base URL `http://localhost:8000`. After login, set **Authorization > Bearer Token**.

| Method | URL | Role | Sample body |
|---|---|---|---|
| POST | /auth/register | public | `{"username":"ravi","password":"Ravi@123"}` |
| POST | /auth/login | public | `{"username":"admin","password":"Admin@123"}` |
| GET | /auth/me | any | - |
| POST | /chat | any | `{"message":"How many leaves do I have?"}` |
| GET | /employees | hr, admin | - |
| GET | /employees/1 | hr, admin | - |
| POST | /employees | hr, admin | `{"name":"Ravi","email":"ravi@example.com","department":"Sales","designation":"Executive","salary":500000}` |
| PUT | /employees/1 | hr, admin | same as POST |
| DELETE | /employees/1 | admin | - |
| POST | /tickets | any | `{"title":"VPN issue","description":"VPN is not connecting","priority":"high"}` |
| GET | /tickets | any (own only unless support/admin) | - |
| PATCH | /tickets/1 | support, admin | `{"status":"closed"}` |
| POST | /documents | hr, admin | form-data: `file` (txt/md/pdf/docx), `access_level` |
| GET | /documents | any (filtered by role) | - |
| DELETE | /documents/1 | admin | - |

## Chat examples
- `How many leave days are allowed?` (HR policy)
- `How do I reset my VPN password?` (support)
- `How many employees are there?` (SQL, hr/admin)
- `Compare the leave policy and IT guide` (research)
- `My laptop is not working` (creates a ticket)


![alt text](<Screenshot 2026-12-18 121543.png>)