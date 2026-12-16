# Midterm Presentation (5 Slides / 6 Minutes)

**Topic:** Technical Service & Repair Tracking System  
**Author:** Turgut Efekan Koç (220706050 — Individual)  

---

## Slide 1: Project Flow & Requirements
- Customer opens request (`OPEN`) $\rightarrow$ Clerk assigns technician (`ASSIGNED`) $\rightarrow$ Technician inspects & submits quote (`QUOTED`).
- If customer **approves**, repair starts (`IN_REPAIR`) and device is later delivered (`DELIVERED`).
- If customer **rejects**, repair never starts and request closes (`CLOSED_REJECTED`).
- Defined 8 functional (`FR-01..FR-08`) and 3 measurable non-functional requirements (`NFR-01..NFR-03`).

---

## Slide 2: Jira Project Plan (`TSTS`)
- Project: `efekoc12345.atlassian.net/jira/software/projects/TSTS/summary`
- Balanced structure: **5 Epics, 10 Stories, 20 Tasks** (2 Stories and 4 Tasks per Epic):
  1. Requirements Analysis & Scope
  2. System Modeling & UML Diagrams
  3. Database Design (ERD) & SQL
  4. Static Testing & Review
  5. Midterm Presentation & Submission Prep
- Every item includes assignee, priority, schedule, and `FR/NFR` labels.

---

## Slide 3: Key Design Decision (UML & ERD)
- **Sequence Diagram:** Separated quote decision into explicit `alt` branches (`[approves]` $\rightarrow$ `IN_REPAIR`, `[rejects]` $\rightarrow$ `CLOSED_REJECTED`) with activation bars and DB return messages.
- **Database (`FR-04` Enforcement):** Enforced the "no repair without approved quote" rule directly in SQLite via `trg_prevent_repair_without_approved_quote`, plus `UNIQUE` on `service_quotes.request_id`.

---

## Slide 4: Working Database & Query Outputs
- SQLite 3 with `PRAGMA foreign_keys = ON`, 5 tables, and performance indexes.
- **Query 1 (`FR-07`) — Open Requests for Technician 1 (Ahmet Yilmaz):**
  - `#2` Lenovo ThinkPad X1 (`ASSIGNED`)
  - `#3` Apple MacBook Air M2 (`QUOTED`)
  - `#4` Sony PlayStation 5 (`IN_REPAIR`)
  - *(Closed `#6 DELIVERED` is excluded.)*
- **Query 2 (`FR-08`) — Quotes Awaiting Customer Decision (`PENDING_APPROVAL`):**
  - Quote `#1` (`#3` MacBook Air M2 — 4250.0)
  - Quote `#2` (`#5` Galaxy Tab S9 — 3600.0)

---

## Slide 5: Static Review Finding & LLM Verification
- **Static Review (Inspection):** Caught missing `CHECK` constraints for `technician_id` / `delivered_at` and wrong `1` vs `0..1` technician modality in the ERD; fixed in both `04-erd.md` and `schema.sql`.
- **LLM Verification & Fixes:** Checked Jira's localized issue types (`Epik`, `Hikaye`, `Görev`) before creating items, balanced all 5 Epics to 2 Stories + 4 Tasks each, and ran `sqlite3` from scratch to verify `queries.sql` outputs and the `FR-04` trigger.
