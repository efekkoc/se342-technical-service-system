# Requirements Specification — Technical Service & Repair Tracking System

**Course:** SE 342 / Software Testing and Verification — Midterm Project  
**Author:** Turgut Efekan Koç (220706050 — Individual)  
**Date:** December 9, 2026  

---

## 1. Functional Requirements

| ID | Title | Description | Verification Criteria |
| :--- | :--- | :--- | :--- |
| **FR-01** | Create Service Request | A customer shall be able to submit a service request with device details (type, brand, model, serial number) and an issue description. | A unique `request_id` is generated, initial status is set to `OPEN`, and `created_at` is recorded. |
| **FR-02** | Assign Technician | A service clerk shall be able to assign an `OPEN` service request to an active technician. | `technician_id` references a valid active technician and request status updates to `ASSIGNED`. |
| **FR-03** | Inspect & Prepare Quote | The assigned technician shall be able to inspect the device and create a price quote with inspection notes and an estimated cost. | Estimated cost must be `> 0`; quote status becomes `PENDING_APPROVAL` and request status becomes `QUOTED`. |
| **FR-04** | Quote Approval & Repair Guard | A customer shall be able to approve (`APPROVED`) a `PENDING_APPROVAL` quote. Repair (`IN_REPAIR`) cannot start without an approved quote. | Attempting to set request status to `IN_REPAIR` without an `APPROVED` quote is rejected by the database. |
| **FR-05** | Quote Rejection & Closure | When a customer rejects (`REJECTED`) a quote, repair must not start and the request must close. | Quote becomes `REJECTED`, `decided_at` is set, and request status transitions to `CLOSED_REJECTED`. |
| **FR-06** | Complete Repair & Deliver | When the technician finishes an `IN_REPAIR` job, status becomes `REPAIR_COMPLETED`; when the clerk hands the device back, status becomes `DELIVERED`. | Transitioning to `DELIVERED` requires a non-null `delivered_at` timestamp. |
| **FR-07** | List Open Requests by Technician | The system shall list all open requests (`ASSIGNED`, `QUOTED`, `IN_REPAIR`, `REPAIR_COMPLETED`) assigned to a selected technician. | Query returns only open requests belonging to the given `technician_id` with customer and device info. |
| **FR-08** | List Pending Quotes | The system shall list all price quotes awaiting customer decision (`PENDING_APPROVAL`). | Query returns only `PENDING_APPROVAL` quotes with request, customer, device, technician, and cost details. |
| **FR-09** | Multi-Criteria Filtered Reporting *(Final)* | The system shall filter service requests by at least two criteria simultaneously (`status`, `priority`, `technician_id`, `date_from`, `date_to`) and display both the matching list and total count. | Given valid filters, both the matching rows and exact `count` are returned in UI and `/api/reports/filter`. |
| **FR-10** | Empty Filter Result & Validation *(Final)* | When no records match the selected filters, the system shall return an empty list and `count = 0`; invalid status, priority, or `date_from > date_to` must be rejected with a clear error. | Zero-match queries return `items = []`, `count = 0`; invalid inputs raise `ValueError` / HTTP 400. |
| **FR-11** | Role-Based Authentication & RBAC *(Final)* | Users must sign in with username and hashed password (`werkzeug.security`); backend routes must enforce role-based access (`ALL`, `CLERK`, `TECHNICIAN`, `CUSTOMER`) and block unauthorized actions. | Wrong password is rejected; a `CUSTOMER` attempting to assign a technician receives HTTP `403`. |

---

## 2. Non-Functional Requirements

| ID | Title | Measurable Criteria | Verification |
| :--- | :--- | :--- | :--- |
| **NFR-01** | Data Integrity | All primary/foreign keys, `NOT NULL`, `UNIQUE`, and `CHECK` constraints must be enforced; invalid statuses, `<= 0` quote amounts, or invalid references must be rejected 100% of the time. | Verified with `PRAGMA foreign_keys = ON` and negative `INSERT`/`UPDATE` tests. |
| **NFR-02** | Query Performance | Up to 10,000 service requests, `FR-07` and `FR-08` queries must execute in ≤ 100 ms on average using indexes. | Verified via `EXPLAIN QUERY PLAN` and `.timer on` in SQLite. |
| **NFR-03** | Status & Timestamp Consistency | All request/quote statuses must be restricted to defined sets via `CHECK` constraints, and `created_at` / decision / delivery timestamps must be stored in ISO-8601 format 100% consistently. | Verified via schema inspection and `seed.sql` execution. |

---

## 3. Scope and Assumptions

**In Scope (Midterm + Final):** Requirements (`FR-01..FR-11`, `NFR-01..NFR-03`), Jira plan, UML diagrams, ERD, SQLite database, working Flask web application (`app/`), Filtered Reporting module, password-hashed RBAC login, static code inspection, dynamic test suite (`pytest`), and final report.  
**Out of Scope:** Billing/payment integration and SMS/email notifications. Since this is an individual submission, the 2-person team `status_history` scope does not apply.

**Assumptions:**
1. Each service request belongs to one customer and one device; the same device can have multiple requests over time.
2. Within midterm scope, at most one quote is created per service request (`UNIQUE` constraint on `service_quotes.request_id`).
3. Open request statuses are `OPEN`, `ASSIGNED`, `QUOTED`, `IN_REPAIR`, and `REPAIR_COMPLETED`; closed statuses are `DELIVERED` and `CLOSED_REJECTED`.
4. Payment is handled physically upon device delivery, so no separate payment table is modeled.
