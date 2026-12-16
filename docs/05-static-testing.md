# Static Testing & Review Log

## 1. Four Static Review Methods

- **Informal Review:** A draft artifact such as a requirements document or SQL script is quickly read by a peer or teammate without a formal meeting or written log to give fast feedback.
- **Walkthrough:** A design document such as UML diagrams or requirements is presented step by step by its author to teammates or stakeholders to walk through scenarios and collect feedback.
- **Technical Review:** A technical artifact such as an ERD or database schema is evaluated by technical peers against agreed technical criteria to discuss alternatives and spot defects.
- **Inspection:** A critical artifact such as a requirements specification or `schema.sql` is examined line by line by trained reviewers under a moderator using a checklist, with all findings formally logged.

---

## 2. Applied Review & Findings

**Method Used:** Inspection  
**Reviewed Artifacts:** `docs/01-requirements.md`, `docs/04-erd.md`, `sql/schema.sql`

### Finding 1
- **Artifact & Location:** `sql/schema.sql` (`service_requests` table) and `docs/01-requirements.md` (`FR-04`)
- **Finding:** The initial schema draft only validated allowed status names via `CHECK (status IN (...))`, without any database-level rule preventing a transition to `IN_REPAIR` when the quote is still `PENDING_APPROVAL` or `REJECTED`.
- **Potential Impact:** A bug in upper layers could allow repair to begin before customer approval, violating `FR-04`.
- **Recommended Fix & Evidence:** Added the `trg_prevent_repair_without_approved_quote` (`BEFORE UPDATE OF status`) trigger in `sql/schema.sql`. Tested on `request_id = 3` (which has a `PENDING_APPROVAL` quote): attempting `UPDATE service_requests SET status = 'IN_REPAIR' WHERE request_id = 3;` raised `FR-04 violation: Cannot start repair without an approved quote.`

### Finding 2
- **Artifact & Location:** `docs/04-erd.md` and `sql/schema.sql` (`service_requests` relationship & constraints)
- **Finding:** The initial ERD drew `TECHNICIANS` to `SERVICE_REQUESTS` as mandatory `1` (`||--o{`), and `schema.sql` lacked status-dependent `CHECK` constraints for `technician_id` and `delivered_at`.
- **Potential Impact:** Contradicted `OPEN` requests (where `technician_id` is `NULL`) and allowed `DELIVERED` records to exist without a `delivered_at` timestamp (`NFR-03`).
- **Recommended Fix & Evidence:** Updated the ERD relationship to optional `0..1` (`|o--o{`) and added `CHECK (status = 'OPEN' OR technician_id IS NOT NULL)` and `CHECK (status != 'DELIVERED' OR delivered_at IS NOT NULL)` in `sql/schema.sql`, then re-verified `seed.sql`.
