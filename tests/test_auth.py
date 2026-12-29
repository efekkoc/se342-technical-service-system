import pytest
from app.db import init_db
from app.web import create_app


@pytest.fixture
def client(tmp_path):
    db_file = tmp_path / "test_auth.db"
    init_db(db_file, with_seed=True)
    app = create_app(db_file)
    app.config["TESTING"] = True
    return app.test_client()


def test_tc12_invalid_login_rejected(client):
    """TC-12 (Auth, Negative): Wrong password does not authenticate."""
    resp = client.post("/login", data={"username": "ayse", "password": "wrongpassword"}, follow_redirects=True)
    assert b"Invalid username or password." in resp.data
    with client.session_transaction() as sess:
        assert "role" not in sess


def test_tc13_customer_cannot_assign_technician(client):
    """TC-13 (RBAC, Security): Customer role is blocked (HTTP 403) from assigning technicians."""
    login_resp = client.post("/login", data={"username": "ayse", "password": "cust123"}, follow_redirects=False)
    assert login_resp.status_code == 302
    with client.session_transaction() as sess:
        assert sess["role"] == "CUSTOMER"

    resp = client.post("/requests/1/assign", data={"technician_id": "1"}, follow_redirects=False)
    assert resp.status_code == 403
