import os

# Use an in-memory-ish throwaway database for tests.
os.environ["DATABASE_URL"] = "sqlite:///./test_tickets.db"

from fastapi.testclient import TestClient  # noqa: E402

from app.main import Base, app, engine  # noqa: E402

client = TestClient(app)


def setup_function():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_create_and_list_tickets():
    r = client.post("/tickets", json={"title": "Printer offline"})
    assert r.status_code == 201
    assert r.json()["status"] == "open"

    r = client.get("/tickets")
    assert r.status_code == 200
    assert [t["title"] for t in r.json()] == ["Printer offline"]


def test_close_ticket():
    created = client.post("/tickets", json={"title": "VPN issue"}).json()
    r = client.patch(f"/tickets/{created['id']}/close")
    assert r.status_code == 200
    assert r.json()["status"] == "closed"


def test_close_missing_ticket_returns_404():
    r = client.patch("/tickets/9999/close")
    assert r.status_code == 404
