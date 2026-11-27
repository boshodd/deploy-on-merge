"""Ticket tracker API.

Deliberately small: the point of this repo is the infrastructure and
automation around the app, not the app itself.
"""
import os

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from sqlalchemy import Column, Integer, String, create_engine
from sqlalchemy.orm import declarative_base, sessionmaker

# SQLite by default so tests and quick local runs need no database.
# docker-compose and AWS set DATABASE_URL to a PostgreSQL connection string.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///./tickets.db")

connect_args = {"check_same_thread": False} if DATABASE_URL.startswith("sqlite") else {}
engine = create_engine(DATABASE_URL, connect_args=connect_args)
SessionLocal = sessionmaker(bind=engine, autoflush=False)
Base = declarative_base()


class Ticket(Base):
    __tablename__ = "tickets"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(200), nullable=False)
    status = Column(String(20), nullable=False, default="open")


Base.metadata.create_all(bind=engine)


class TicketIn(BaseModel):
    title: str


class TicketOut(BaseModel):
    id: int
    title: str
    status: str


app = FastAPI(title="Ticket Tracker")


@app.get("/health")
def health():
    """Used by the load balancer and by deploy health checks."""
    return {"status": "ok"}


@app.post("/tickets", response_model=TicketOut, status_code=201)
def create_ticket(payload: TicketIn):
    with SessionLocal() as db:
        ticket = Ticket(title=payload.title)
        db.add(ticket)
        db.commit()
        db.refresh(ticket)
        return TicketOut(id=ticket.id, title=ticket.title, status=ticket.status)


@app.get("/tickets", response_model=list[TicketOut])
def list_tickets():
    with SessionLocal() as db:
        rows = db.query(Ticket).order_by(Ticket.id).all()
        return [TicketOut(id=r.id, title=r.title, status=r.status) for r in rows]


@app.patch("/tickets/{ticket_id}/close", response_model=TicketOut)
def close_ticket(ticket_id: int):
    with SessionLocal() as db:
        ticket = db.get(Ticket, ticket_id)
        if ticket is None:
            raise HTTPException(status_code=404, detail="Ticket not found")
        ticket.status = "closed"
        db.commit()
        db.refresh(ticket)
        return TicketOut(id=ticket.id, title=ticket.title, status=ticket.status)
