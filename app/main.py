from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import auth, chat, documents, employees, tickets
from services.seed_service import initialise


@asynccontextmanager
async def lifespan(app: FastAPI):
    initialise()
    yield


app = FastAPI(title="Enterprise AI Assistant", lifespan=lifespan)
for module in (auth, chat, documents, employees, tickets):
    app.include_router(module.router)


@app.get("/")
def home():
    return {"message": "Enterprise AI Assistant is running", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}
