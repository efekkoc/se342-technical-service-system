-- SE 342 Software Testing and Verification - Midterm Project
-- Technical Service & Repair Tracking System (SQLite 3)

PRAGMA foreign_keys = ON;

CREATE TABLE customers (
    customer_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name   TEXT NOT NULL,
    phone       TEXT NOT NULL UNIQUE,
    email       TEXT UNIQUE,
    created_at  TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
);

CREATE TABLE devices (
    device_id     INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id   INTEGER NOT NULL,
    device_type   TEXT NOT NULL,
    brand         TEXT NOT NULL,
    model         TEXT NOT NULL,
    serial_number TEXT NOT NULL UNIQUE,
    created_at    TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT
);

CREATE TABLE technicians (
    technician_id INTEGER PRIMARY KEY AUTOINCREMENT,
    full_name     TEXT NOT NULL,
    specialty     TEXT NOT NULL,
    phone         TEXT NOT NULL UNIQUE,
    is_active     INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1))
);

-- Open statuses: OPEN, ASSIGNED, QUOTED, IN_REPAIR, REPAIR_COMPLETED
-- Closed statuses: DELIVERED, CLOSED_REJECTED
CREATE TABLE service_requests (
    request_id        INTEGER PRIMARY KEY AUTOINCREMENT,
    customer_id       INTEGER NOT NULL,
    device_id         INTEGER NOT NULL,
    technician_id     INTEGER,
    issue_description TEXT NOT NULL,
    priority          TEXT NOT NULL DEFAULT 'MEDIUM'
                      CHECK (priority IN ('LOW', 'MEDIUM', 'HIGH', 'URGENT')),
    status            TEXT NOT NULL DEFAULT 'OPEN'
                      CHECK (status IN (
                          'OPEN',
                          'ASSIGNED',
                          'QUOTED',
                          'IN_REPAIR',
                          'REPAIR_COMPLETED',
                          'DELIVERED',
                          'CLOSED_REJECTED'
                      )),
    created_at        TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    updated_at        TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    delivered_at      TEXT,
    FOREIGN KEY (customer_id) REFERENCES customers(customer_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    FOREIGN KEY (device_id) REFERENCES devices(device_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    FOREIGN KEY (technician_id) REFERENCES technicians(technician_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CHECK (status = 'OPEN' OR technician_id IS NOT NULL),
    CHECK (status != 'DELIVERED' OR delivered_at IS NOT NULL)
);

CREATE TABLE service_quotes (
    quote_id         INTEGER PRIMARY KEY AUTOINCREMENT,
    request_id       INTEGER NOT NULL UNIQUE,
    technician_id    INTEGER NOT NULL,
    inspection_notes TEXT NOT NULL,
    estimated_cost   REAL NOT NULL CHECK (estimated_cost > 0),
    status           TEXT NOT NULL DEFAULT 'PENDING_APPROVAL'
                     CHECK (status IN ('PENDING_APPROVAL', 'APPROVED', 'REJECTED')),
    created_at       TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
    decided_at       TEXT,
    FOREIGN KEY (request_id) REFERENCES service_requests(request_id)
        ON UPDATE CASCADE
        ON DELETE CASCADE,
    FOREIGN KEY (technician_id) REFERENCES technicians(technician_id)
        ON UPDATE CASCADE
        ON DELETE RESTRICT,
    CHECK (status = 'PENDING_APPROVAL' OR decided_at IS NOT NULL)
);

-- Business Rule (FR-04): Repair cannot start without an approved quote.
CREATE TRIGGER trg_prevent_repair_without_approved_quote
BEFORE UPDATE OF status ON service_requests
FOR EACH ROW
WHEN NEW.status = 'IN_REPAIR'
BEGIN
    SELECT CASE
        WHEN NOT EXISTS (
            SELECT 1
            FROM service_quotes q
            WHERE q.request_id = NEW.request_id
              AND q.status = 'APPROVED'
        )
        THEN RAISE(ABORT, 'FR-04 violation: Cannot start repair without an approved quote.')
    END;
END;

CREATE INDEX idx_requests_tech_status ON service_requests(technician_id, status);
CREATE INDEX idx_quotes_status ON service_quotes(status);
CREATE INDEX idx_devices_customer ON devices(customer_id);
