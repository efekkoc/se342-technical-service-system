import sqlite3
import pytest
from app.db import get_connection, init_db
from app import services


@pytest.fixture
def conn(tmp_path):
    db_file = tmp_path / "test_service.db"
    init_db(db_file, with_seed=True)
    connection = get_connection(db_file)
    yield connection
    connection.close()


def test_tc01_open_requests_for_technician(conn):
    """TC-01 (FR-07): Existing function returns open requests for technician 1."""
    rows = services.get_open_requests_by_technician(conn, 1)
    ids = {r["request_id"] for r in rows}
    assert ids == {2, 3, 4}


def test_tc02_pending_quotes_list(conn):
    """TC-02 (FR-08): Existing function returns only PENDING_APPROVAL quotes."""
    rows = services.get_pending_quotes(conn)
    ids = [r["quote_id"] for r in rows]
    assert ids == [1, 2]


def test_tc03_prevent_repair_without_approved_quote(conn):
    """TC-03 (FR-04): DB trigger blocks IN_REPAIR when quote is PENDING_APPROVAL."""
    with pytest.raises(sqlite3.DatabaseError, match="FR-04 violation"):
        services.start_repair(conn, 3)


def test_tc04_reject_quote_closes_request(conn):
    """TC-04 (FR-05): Rejecting a quote closes request as CLOSED_REJECTED."""
    services.decide_quote(conn, 1, "REJECTED")
    req = conn.execute("SELECT status FROM service_requests WHERE request_id = 3").fetchone()
    assert req["status"] == "CLOSED_REJECTED"


def test_tc05_negative_quote_cost_rejected(conn):
    """TC-05 (FR-03, NFR-01): Zero or negative quote cost is rejected by CHECK constraint."""
    services.assign_technician(conn, 1, 1)
    with pytest.raises(sqlite3.IntegrityError):
        services.create_quote(conn, 1, 1, "Needs cable", -10.0)
