import database as db
from classifier import classify_complaint,detect_priority
import main
from fastapi.testclient import TestClient

def test_classifier():
    assert classify_complaint('refund payment')=='Refund'
    assert detect_priority('money deducted')=='High'
def test_crud(tmp_path,monkeypatch):
    monkeypatch.setattr(db,'DB_NAME',str(tmp_path/'test.db'));db.init()
    i=db.create_ticket('Demo','refund','Refund','Medium');assert db.read(i)['status']=='Open'
    assert db.update(i,'Resolved');assert db.read(i)['status']=='Resolved';assert db.delete(i);assert db.read(i) is None

def test_chat(tmp_path, monkeypatch):

    monkeypatch.setattr(
        db, "DB_NAME", str(tmp_path / "test.db")
    )

    monkeypatch.setenv(
        "SUPPORT_API_KEY", "test-secret-key"
    )

    class Mock:
        def ask(self, q):
            return {
                "answer": "Human support",
                "resolved": False,
                "sources": []
            }

    monkeypatch.setattr(
        main, "get_rag", lambda: Mock()
    )

    with TestClient(main.app) as c:

        assert c.get("/health").status_code == 200

        r = c.post(
            "/chat",
            headers={
                "X-API-Key": "test-secret-key"
            },
            json={
                "name": "Demo",
                "question": "money deducted"
            }
        )

        assert r.status_code == 200
        assert r.json()["ticket_created"]

def test_api_security(tmp_path, monkeypatch):

    monkeypatch.setattr(
        db, "DB_NAME", str(tmp_path / "security.db")
    )

    monkeypatch.setenv(
        "SUPPORT_API_KEY", "test-secret-key"
    )

    with TestClient(main.app) as c:

        # Missing API key
        assert c.get("/tickets").status_code == 401

        # Invalid API key
        assert c.get(
            "/tickets",
            headers={"X-API-Key": "wrong-key"}
        ).status_code == 401

        # Valid API key
        assert c.get(
            "/tickets",
            headers={"X-API-Key": "test-secret-key"}
        ).status_code == 200

        # Public health endpoint
        assert c.get("/health").status_code == 200