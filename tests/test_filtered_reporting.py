import pytest
from app.db import get_connection, init_db
from app import services
from app.web import create_app


@pytest.fixture
def conn(tmp_path):
    db_file = tmp_path / "test_report.db"
    init_db(db_file, with_seed=True)
    connection = get_connection(db_file)
    yield connection
    connection.close()


@pytest.fixture
def client(tmp_path):
    db_file = tmp_path / "test_web.db"
    init_db(db_file, with_seed=True)
    app = create_app(db_file)
    app.config["TESTING"] = True
    return app.test_client()


def test_tc06_filter_two_criteria_normal(conn):
    """TC-06 (FR-09, Normal): Filter by status=QUOTED and priority=HIGH."""
    res = services.filter_service_requests(conn, status="QUOTED", priority="HIGH")
    assert res["count"] == 1
    assert res["items"][0]["request_id"] == 5


def test_tc07_filter_zero_matches_empty_result(conn):
    """TC-07 (FR-10, Boundary): Valid filter combination with 0 matches returns empty list and count 0."""
    res = services.filter_service_requests(conn, status="DELIVERED", priority="URGENT")
    assert res["count"] == 0
    assert res["items"] == []


def test_tc08_filter_same_day_date_boundary(conn):
    """TC-08 (FR-09, Boundary): date_from == date_to == 2026-12-07 includes both requests created that day."""
    res = services.filter_service_requests(conn, date_from="2026-12-07", date_to="2026-12-07")
    ids = {r["request_id"] for r in res["items"]}
    assert res["count"] == 2
    assert ids == {2, 5}


def test_tc09_filter_invalid_status_and_inverted_dates(conn):
    """TC-09 (FR-10, Negative): Invalid status or date_from > date_to raises ValueError."""
    with pytest.raises(ValueError, match="Invalid status"):
        services.filter_service_requests(conn, status="INVALID_STATE")
    with pytest.raises(ValueError, match="date_from"):
        services.filter_service_requests(conn, date_from="2026-12-10", date_to="2026-12-01")


def test_tc10_end_to_end_workflow_integration(client):
    """TC-10 (FR-01..FR-06, Integration): Full lifecycle through Flask routes updates filtered report."""
    client.post("/requests", data={"customer_id": "1", "device_id": "2", "issue_description": "Mic broken", "priority": "URGENT"})
    client.post("/requests/9/assign", data={"technician_id": "2"})
    client.post("/requests/9/quote", data={"technician_id": "2", "inspection_notes": "Mic module", "estimated_cost": "950"})
    client.post("/quotes/6/decide", data={"decision": "APPROVED"})
    client.post("/requests/9/start-repair")
    client.post("/requests/9/complete-repair")
    client.post("/requests/9/deliver")

    resp = client.get("/api/reports/filter?status=DELIVERED&priority=URGENT")
    assert resp.status_code == 200
    data = resp.get_json()
    assert data["count"] == 1
    assert data["items"][0]["request_id"] == 9


def test_tc11_web_ui_filtered_report_zero_and_match(client):
    """TC-11 (FR-09, FR-10, UI): Web UI shows Matching Records: 1 and Matching Records: 0."""
    r1 = client.get("/?filter_status=QUOTED&filter_priority=MEDIUM")
    assert r1.status_code == 200
    assert b"Matching Records: 1" in r1.data
    assert b"Apple MacBook Air M2" in r1.data

    r0 = client.get("/?filter_status=OPEN&filter_priority=URGENT")
    assert r0.status_code == 200
    assert b"Matching Records: 0" in r0.data
    assert b"No matching service requests found (0)." in r0.data
