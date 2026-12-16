# Relational Database Design (ERD)

## 1. Entity-Relationship Diagram (Crow's Foot Notation)

![ERD Diagram](diagrams/erd-diagram.svg)

- **PK:** Primary Key
- **FK:** Foreign Key
- **UK:** Unique Key
- **Cardinality & Modality:**
  - `||--o{` : Mandatory 1 to 0 or many (`1 : 0..N`)
  - `|o--o{` : Optional 0 or 1 to 0 or many (`0..1 : 0..N` — `technician_id` is `NULL` while a request is `OPEN`)
  - `||--o|` : Mandatory 1 to 0 or 1 (`1 : 0..1` — at most one quote per request)

```mermaid
erDiagram
    CUSTOMERS {
        INTEGER customer_id PK
        TEXT full_name "NOT NULL"
        TEXT phone UK "NOT NULL"
        TEXT email UK "NULLABLE"
        TEXT created_at "NOT NULL"
    }

    DEVICES {
        INTEGER device_id PK
        INTEGER customer_id FK "NOT NULL"
        TEXT device_type "NOT NULL"
        TEXT brand "NOT NULL"
        TEXT model "NOT NULL"
        TEXT serial_number UK "NOT NULL"
        TEXT created_at "NOT NULL"
    }

    TECHNICIANS {
        INTEGER technician_id PK
        TEXT full_name "NOT NULL"
        TEXT specialty "NOT NULL"
        TEXT phone UK "NOT NULL"
        INTEGER is_active "NOT NULL, CHECK(0 or 1)"
    }

    SERVICE_REQUESTS {
        INTEGER request_id PK
        INTEGER customer_id FK "NOT NULL"
        INTEGER device_id FK "NOT NULL"
        INTEGER technician_id FK "NULLABLE (when OPEN)"
        TEXT issue_description "NOT NULL"
        TEXT priority "NOT NULL, CHECK(LOW/MEDIUM/HIGH/URGENT)"
        TEXT status "NOT NULL, CHECK(7 statuses)"
        TEXT created_at "NOT NULL"
        TEXT updated_at "NOT NULL"
        TEXT delivered_at "NULLABLE"
    }

    SERVICE_QUOTES {
        INTEGER quote_id PK
        INTEGER request_id FK,UK "NOT NULL"
        INTEGER technician_id FK "NOT NULL"
        TEXT inspection_notes "NOT NULL"
        REAL estimated_cost "NOT NULL, CHECK(> 0)"
        TEXT status "NOT NULL, CHECK(PENDING_APPROVAL/APPROVED/REJECTED)"
        TEXT created_at "NOT NULL"
        TEXT decided_at "NULLABLE"
    }

    CUSTOMERS ||--o{ DEVICES : "owns"
    CUSTOMERS ||--o{ SERVICE_REQUESTS : "submits"
    DEVICES ||--o{ SERVICE_REQUESTS : "belongs_to"
    TECHNICIANS |o--o{ SERVICE_REQUESTS : "assigned_to"
    TECHNICIANS ||--o{ SERVICE_QUOTES : "prepares"
    SERVICE_REQUESTS ||--o| SERVICE_QUOTES : "has"
```

## 2. Integrity & Design Decisions
- **1:0..1 Quote Rule:** The `UNIQUE` constraint on `service_quotes.request_id` ensures at most one quote per request.
- **Optional Technician Modality (`0..1`):** `technician_id` can be `NULL` in `OPEN` status (`|o--o{`), while `CHECK (status = 'OPEN' OR technician_id IS NOT NULL)` enforces assignment for all subsequent statuses.
- **No Repair Without Approval (`FR-04`):** `trg_prevent_repair_without_approved_quote` (`BEFORE UPDATE OF status`) aborts any transition to `IN_REPAIR` unless an `APPROVED` quote exists for that `request_id`.
- **Indexes (`NFR-02`):** `idx_requests_tech_status` and `idx_quotes_status` keep both reporting queries fast.
