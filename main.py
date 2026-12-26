
import os
import secrets

from contextlib import asynccontextmanager
from functools import lru_cache
from typing import Literal

from fastapi import FastAPI, HTTPException, Depends, Header
from pydantic import BaseModel, Field
from dotenv import load_dotenv

import database as db
from classifier import classify_complaint, detect_priority
from rag_engine import SupportRAG

# Load environment variables
load_dotenv()


# API Key Authentication
def verify_api_key(x_api_key: str = Header(default="")):
    expected = os.getenv("SUPPORT_API_KEY", "")

    if not expected or not secrets.compare_digest(
        x_api_key.encode("utf-8"),
        expected.encode("utf-8")
    ):
        raise HTTPException(
            status_code=401,
            detail="Unauthorized: Invalid API Key"
        )


# Database Initialization
@asynccontextmanager
async def lifespan(app):
    db.init()
    yield


# FastAPI Application
app = FastAPI(
    title="AI Customer Support API",
    description="AI-powered customer support using Gemini and RAG",
    version="1.0.0",
    lifespan=lifespan
)


# Load RAG Engine
@lru_cache(maxsize=1)
def get_rag():
    return SupportRAG()


# Request Models
class CustomerQuery(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    question: str = Field(min_length=1, max_length=2000)


class TicketUpdate(BaseModel):
    status: Literal["Open", "Pending", "Resolved"]


# Home Endpoint
@app.get("/")
def home():
    return {
        "message": "AI Customer Support API",
        "version": "1.0.0"
    }


# Health Check
@app.get("/health")
def health():
    return {"status": "running"}


# Create Ticket
@app.post(
    "/tickets",
    status_code=201,
    dependencies=[Depends(verify_api_key)]
)
def add_ticket(q: CustomerQuery):
    ticket_id = db.create_ticket(
        q.name,
        q.question,
        classify_complaint(q.question),
        detect_priority(q.question)
    )

    return {
        "ticket_id": ticket_id,
        "status": "Open"
    }


# Get All Tickets
@app.get(
    "/tickets",
    dependencies=[Depends(verify_api_key)]
)
def all_tickets():
    return db.read()


# Get Single Ticket
@app.get(
    "/tickets/{ticket_id}",
    dependencies=[Depends(verify_api_key)]
)
def single(ticket_id: int):
    result = db.read(ticket_id)

    if result is None:
        raise HTTPException(404, "Ticket not found")

    return result


# Update Ticket
@app.patch(
    "/tickets/{ticket_id}",
    dependencies=[Depends(verify_api_key)]
)
def change(ticket_id: int, data: TicketUpdate):
    if not db.update(ticket_id, data.status):
        raise HTTPException(404, "Ticket not found")

    return {"status": data.status}


# Delete Ticket
@app.delete(
    "/tickets/{ticket_id}",
    dependencies=[Depends(verify_api_key)]
)
def remove(ticket_id: int):
    if not db.delete(ticket_id):
        raise HTTPException(404, "Ticket not found")

    return {"message": "Ticket deleted"}


# AI Customer Support Chat
@app.post(
    "/chat",
    dependencies=[Depends(verify_api_key)]
)
def chat(q: CustomerQuery):

    if not q.question.strip() or not q.name.strip():
        raise HTTPException(400, "Blank input")

    category = classify_complaint(q.question)
    priority = detect_priority(q.question)

    try:
        result = get_rag().ask(q.question)

    except Exception:
        result = {
            "answer": (
                "AI service unavailable. "
                "Human support required."
            ),
            "resolved": False,
            "sources": []
        }

    needs = (
        not result["resolved"]
        or priority == "High"
        or category == "Refund"
    )

    ticket_id = (
        db.create_ticket(
            q.name,
            q.question,
            category,
            priority
        )
        if needs else None
    )

    return {
        "customer": q.name,
        "question": q.question,
        "answer": result["answer"],
        "category": category,
        "priority": priority,
        "needs_human_support": needs,
        "ticket_created": ticket_id is not None,
        "ticket_id": ticket_id,
        "sources": result["sources"]
    }
