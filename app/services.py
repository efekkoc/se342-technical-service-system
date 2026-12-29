from datetime import datetime, timezone

OPEN_STATUSES = ("OPEN", "ASSIGNED", "QUOTED", "IN_REPAIR", "REPAIR_COMPLETED")
ALL_STATUSES = OPEN_STATUSES + ("DELIVERED", "CLOSED_REJECTED")
ALL_PRIORITIES = ("LOW", "MEDIUM", "HIGH", "URGENT")


def _utc_now():
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def list_customers(conn):
    return [dict(r) for r in conn.execute("SELECT * FROM customers ORDER BY customer_id").fetchall()]


def list_devices(conn):
    return [
        dict(r)
        for r in conn.execute(
            """
            SELECT d.*, c.full_name AS customer_name
            FROM devices d
            JOIN customers c ON c.customer_id = d.customer_id
            ORDER BY d.device_id
            """
        ).fetchall()
    ]


def list_technicians(conn):
    return [dict(r) for r in conn.execute("SELECT * FROM technicians WHERE is_active = 1 ORDER BY technician_id").fetchall()]


def list_all_requests(conn):
    return [
        dict(r)
        for r in conn.execute(
            """
            SELECT sr.*, c.full_name AS customer_name,
                   d.device_type || ' - ' || d.brand || ' ' || d.model AS device_info,
                   t.full_name AS technician_name,
                   sq.quote_id, sq.estimated_cost, sq.status AS quote_status
            FROM service_requests sr
            JOIN customers c ON c.customer_id = sr.customer_id
            JOIN devices d ON d.device_id = sr.device_id
            LEFT JOIN technicians t ON t.technician_id = sr.technician_id
            LEFT JOIN service_quotes sq ON sq.request_id = sr.request_id
            ORDER BY sr.request_id DESC
            """
        ).fetchall()
    ]


def create_service_request(conn, customer_id, device_id, issue_description, priority="MEDIUM"):
    """FR-01: Create a new service request in OPEN status."""
    desc = (issue_description or "").strip()
    if not desc:
        raise ValueError("Issue description cannot be empty.")
    device = conn.execute("SELECT customer_id FROM devices WHERE device_id = ?", (device_id,)).fetchone()
    if not device:
        raise ValueError("Selected device does not exist.")
    if device["customer_id"] != int(customer_id):
        raise ValueError("Device does not belong to the selected customer.")

    now = _utc_now()
    cur = conn.execute(
        """
        INSERT INTO service_requests (customer_id, device_id, issue_description, priority, status, created_at, updated_at)
        VALUES (?, ?, ?, ?, 'OPEN', ?, ?)
        """,
        (customer_id, device_id, desc, priority, now, now),
    )
    conn.commit()
    return cur.lastrowid


def assign_technician(conn, request_id, technician_id):
    """FR-02: Assign an OPEN service request to an active technician."""
    req = conn.execute("SELECT status FROM service_requests WHERE request_id = ?", (request_id,)).fetchone()
    if not req:
        raise ValueError("Service request not found.")
    if req["status"] != "OPEN":
        raise ValueError("Only OPEN requests can be assigned.")
    tech = conn.execute("SELECT is_active FROM technicians WHERE technician_id = ?", (technician_id,)).fetchone()
    if not tech or tech["is_active"] != 1:
        raise ValueError("Active technician not found.")

    conn.execute(
        "UPDATE service_requests SET technician_id = ?, status = 'ASSIGNED', updated_at = ? WHERE request_id = ?",
        (technician_id, _utc_now(), request_id),
    )
    conn.commit()


def create_quote(conn, request_id, technician_id, inspection_notes, estimated_cost):
    """FR-03: Create a price quote (PENDING_APPROVAL) and set request to QUOTED."""
    notes = (inspection_notes or "").strip()
    if not notes:
        raise ValueError("Inspection notes cannot be empty.")
    req = conn.execute("SELECT status, technician_id FROM service_requests WHERE request_id = ?", (request_id,)).fetchone()
    if not req:
        raise ValueError("Service request not found.")
    if req["status"] != "ASSIGNED":
        raise ValueError("Quote can only be created for ASSIGNED requests.")

    now = _utc_now()
    cur = conn.execute(
        """
        INSERT INTO service_quotes (request_id, technician_id, inspection_notes, estimated_cost, status, created_at)
        VALUES (?, ?, ?, ?, 'PENDING_APPROVAL', ?)
        """,
        (request_id, technician_id, notes, float(estimated_cost), now),
    )
    conn.execute(
        "UPDATE service_requests SET status = 'QUOTED', updated_at = ? WHERE request_id = ?",
        (now, request_id),
    )
    conn.commit()
    return cur.lastrowid


def decide_quote(conn, quote_id, decision):
    """FR-04 & FR-05: Customer approves or rejects a PENDING_APPROVAL quote."""
    if decision not in ("APPROVED", "REJECTED"):
        raise ValueError("Decision must be APPROVED or REJECTED.")
    quote = conn.execute("SELECT request_id, status FROM service_quotes WHERE quote_id = ?", (quote_id,)).fetchone()
    if not quote:
        raise ValueError("Quote not found.")
    if quote["status"] != "PENDING_APPROVAL":
        raise ValueError("Quote has already been decided.")

    now = _utc_now()
    conn.execute(
        "UPDATE service_quotes SET status = ?, decided_at = ? WHERE quote_id = ?",
        (decision, now, quote_id),
    )
    if decision == "REJECTED":
        conn.execute(
            "UPDATE service_requests SET status = 'CLOSED_REJECTED', updated_at = ? WHERE request_id = ?",
            (now, quote["request_id"]),
        )
    conn.commit()


def start_repair(conn, request_id):
    """FR-04: Start repair (DB trigger blocks if no APPROVED quote exists)."""
    req = conn.execute("SELECT status FROM service_requests WHERE request_id = ?", (request_id,)).fetchone()
    if not req:
        raise ValueError("Service request not found.")
    conn.execute(
        "UPDATE service_requests SET status = 'IN_REPAIR', updated_at = ? WHERE request_id = ?",
        (_utc_now(), request_id),
    )
    conn.commit()


def complete_repair(conn, request_id):
    """FR-06: Mark an IN_REPAIR request as REPAIR_COMPLETED."""
    req = conn.execute("SELECT status FROM service_requests WHERE request_id = ?", (request_id,)).fetchone()
    if not req or req["status"] != "IN_REPAIR":
        raise ValueError("Only IN_REPAIR requests can be completed.")
    conn.execute(
        "UPDATE service_requests SET status = 'REPAIR_COMPLETED', updated_at = ? WHERE request_id = ?",
        (_utc_now(), request_id),
    )
    conn.commit()


def deliver_device(conn, request_id):
    """FR-06: Deliver a REPAIR_COMPLETED device and close as DELIVERED."""
    req = conn.execute("SELECT status FROM service_requests WHERE request_id = ?", (request_id,)).fetchone()
    if not req or req["status"] != "REPAIR_COMPLETED":
        raise ValueError("Only REPAIR_COMPLETED requests can be delivered.")
    now = _utc_now()
    conn.execute(
        "UPDATE service_requests SET status = 'DELIVERED', updated_at = ?, delivered_at = ? WHERE request_id = ?",
        (now, now, request_id),
    )
    conn.commit()


def get_open_requests_by_technician(conn, technician_id):
    """FR-07: Open requests assigned to a selected technician."""
    rows = conn.execute(
        """
        SELECT sr.request_id, t.full_name AS technician_name, c.full_name AS customer_name,
               d.device_type || ' - ' || d.brand || ' ' || d.model AS device_info,
               sr.priority, sr.status, sr.created_at
        FROM service_requests sr
        JOIN technicians t ON t.technician_id = sr.technician_id
        JOIN customers c ON c.customer_id = sr.customer_id
        JOIN devices d ON d.device_id = sr.device_id
        WHERE sr.technician_id = ?
          AND sr.status IN ('OPEN', 'ASSIGNED', 'QUOTED', 'IN_REPAIR', 'REPAIR_COMPLETED')
        ORDER BY sr.created_at DESC
        """,
        (technician_id,),
    ).fetchall()
    return [dict(r) for r in rows]


def get_pending_quotes(conn):
    """FR-08: Quotes awaiting customer decision."""
    rows = conn.execute(
        """
        SELECT sq.quote_id, sq.request_id, c.full_name AS customer_name,
               d.brand || ' ' || d.model AS device_model, t.full_name AS technician_name,
               sq.estimated_cost, sq.status AS quote_status, sr.status AS request_status,
               sq.created_at AS quoted_at
        FROM service_quotes sq
        JOIN service_requests sr ON sr.request_id = sq.request_id
        JOIN customers c ON c.customer_id = sr.customer_id
        JOIN devices d ON d.device_id = sr.device_id
        JOIN technicians t ON t.technician_id = sq.technician_id
        WHERE sq.status = 'PENDING_APPROVAL'
        ORDER BY sq.created_at ASC
        """
    ).fetchall()
    return [dict(r) for r in rows]


def filter_service_requests(conn, status=None, priority=None, technician_id=None, date_from=None, date_to=None):
    """FR-09 & FR-10: Filter service requests by multiple criteria and return items + count."""
    status = (status or "").strip() or None
    priority = (priority or "").strip() or None
    date_from = (date_from or "").strip() or None
    date_to = (date_to or "").strip() or None

    if status and status not in ALL_STATUSES:
        raise ValueError(f"Invalid status filter: {status}")
    if priority and priority not in ALL_PRIORITIES:
        raise ValueError(f"Invalid priority filter: {priority}")
    if date_from and date_to and date_from > date_to:
        raise ValueError("date_from cannot be later than date_to.")

    clauses = []
    params = []
    if status:
        clauses.append("sr.status = ?")
        params.append(status)
    if priority:
        clauses.append("sr.priority = ?")
        params.append(priority)
    if technician_id is not None and str(technician_id).strip() != "":
        clauses.append("sr.technician_id = ?")
        params.append(int(technician_id))
    if date_from:
        clauses.append("substr(sr.created_at, 1, 10) >= ?")
        params.append(date_from)
    if date_to:
        clauses.append("substr(sr.created_at, 1, 10) <= ?")
        params.append(date_to)

    where_sql = ("WHERE " + " AND ".join(clauses)) if clauses else ""
    sql = f"""
        SELECT sr.request_id, c.full_name AS customer_name,
               d.device_type || ' - ' || d.brand || ' ' || d.model AS device_info,
               t.full_name AS technician_name, sr.priority, sr.status, sr.created_at
        FROM service_requests sr
        JOIN customers c ON c.customer_id = sr.customer_id
        JOIN devices d ON d.device_id = sr.device_id
        LEFT JOIN technicians t ON t.technician_id = sr.technician_id
        {where_sql}
        ORDER BY sr.created_at DESC, sr.request_id DESC
    """
    rows = [dict(r) for r in conn.execute(sql, params).fetchall()]
    return {"items": rows, "count": len(rows)}
