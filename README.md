# SE 342 — Technical Service & Repair Tracking System (Midterm + Final)

- **Student:** Turgut Efekan Koç (Student ID: `220706050`)
- **Team:** Individual
- **Jira Project:** https://efekoc12345.atlassian.net/jira/software/projects/TSTS/summary
- **GitHub Repository:** https://github.com/efekkoc/se342-technical-service-system
- **Demo Video (YouTube Unlisted, 2m 49s):** https://www.youtube.com/watch?v=BCrTkDZhoz4
- **Database:** SQLite 3 (`technical_service.db`)

### Repository Versions (Midterm vs Final)
- **`main` branch (Final):** Working Flask + SQLite app (`app/`), Filtered Reporting (`FR-09`, `FR-10`), password-hashed RBAC login (`FR-11`), 13 automated tests (`tests/`), test evidence (`docs/evidence/`), and Final Report (`docs/Final_Report_TurgutEfekanKoc_220706050.pdf`).
- **`v1.0-midterm` tag (Midterm):** Exact midterm snapshot — requirements (`FR-01..FR-08`, `NFR-01..NFR-03`), Jira plan, UML/ERD diagrams, SQLite scripts, static testing, and 5-slide presentation.

---

## Statuses Considered as Open Requests
In `service_requests.status`, the following statuses are treated as **open requests**:
- `OPEN`, `ASSIGNED`, `QUOTED`, `IN_REPAIR`, `REPAIR_COMPLETED`

Closed statuses:
- `DELIVERED`, `CLOSED_REJECTED`

---

## Running the Working Application (Final)

```bash
# 1. Create virtual environment and install dependencies
python3 -m venv .venv
source .venv/bin/activate
pip install flask pytest

# 2. (Optional) Reset database from schema.sql and seed.sql
rm -f technical_service.db
sqlite3 technical_service.db < sql/schema.sql
sqlite3 technical_service.db < sql/seed.sql

# 3. Start the Flask web application (http://127.0.0.1:5050)
PYTHONPATH=. python3 app/web.py
```

---

## Running Automated Dynamic Tests (`pytest`)

```bash
PYTHONPATH=. .venv/bin/pytest -v tests/test_core.py tests/test_filtered_reporting.py tests/test_auth.py
```

## Demo Login Accounts (RBAC)
| Role | Username | Password | Allowed Actions |
| :--- | :--- | :--- | :--- |
| Admin (`ALL`) | `admin` | `admin123` | Full workflow access |
| Service Clerk (`CLERK`) | `clerk` | `clerk123` | Open request, assign technician, deliver device |
| Technician (`TECHNICIAN`) | `ahmet` / `zeynep` | `tech123` | Create quote, start repair, complete repair |
| Customer (`CUSTOMER`) | `ayse` / `burak` | `cust123` | Open request, approve/reject quote |

---

## Deliverables
- `app/` — Working Flask + SQLite application (`db.py`, `services.py`, `web.py`, `templates/login.html`, `templates/index.html`)
- `tests/` — 13 automated tests (`test_core.py`, `test_filtered_reporting.py`, `test_auth.py`)
- `sql/` — `schema.sql`, `seed.sql`, `queries.sql`, `outputs.txt`
- `docs/` — Requirements (`01-requirements.md`), Jira Plan (`02-jira-plan.md`), UML (`03-uml-diagrams.md`), ERD (`04-erd.md`), Static Testing (`05-static-testing.md`), Final Report (`Final_Report_TurgutEfekanKoc_220706050.pdf`), and test evidence logs (`docs/evidence/`)
