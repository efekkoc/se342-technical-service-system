# SE 342 — Technical Service & Repair Tracking System (Midterm)

- **Student:** Turgut Efekan Koç (Student ID: `220706050`)
- **Team:** Individual
- **Jira Project:** https://efekoc12345.atlassian.net/jira/software/projects/TSTS/summary
- **Database:** SQLite 3

---

## Statuses Considered as Open Requests
In `service_requests.status`, the following statuses are treated as **open requests**:
- `OPEN`, `ASSIGNED`, `QUOTED`, `IN_REPAIR`, `REPAIR_COMPLETED`

Closed statuses:
- `DELIVERED`, `CLOSED_REJECTED`

*(In Query 1, which lists open service requests assigned to a selected technician, records in `ASSIGNED`, `QUOTED`, `IN_REPAIR`, and `REPAIR_COMPLETED` are returned.)*

---

## SQL Execution Order

To initialize a fresh SQLite database, load demo data, and execute the required queries:

```bash
rm -f technical_service.db
sqlite3 technical_service.db < sql/schema.sql
sqlite3 technical_service.db < sql/seed.sql
sqlite3 -header -column technical_service.db < sql/queries.sql
```

---

## Deliverables
- [README.md](README.md)
- [docs/01-requirements.md](docs/01-requirements.md)
- [docs/02-jira-plan.md](docs/02-jira-plan.md)
- [docs/03-uml-diagrams.md](docs/03-uml-diagrams.md)
- [docs/04-erd.md](docs/04-erd.md)
- [sql/schema.sql](sql/schema.sql)
- [sql/seed.sql](sql/seed.sql)
- [sql/queries.sql](sql/queries.sql)
- [sql/outputs.txt](sql/outputs.txt)
- [docs/05-static-testing.md](docs/05-static-testing.md)
- [docs/06-presentation.md](docs/06-presentation.md)
- [docs/presentation.html](docs/presentation.html) *(5-slide presentation deck)*
- [docs/presentation.pdf](docs/presentation.pdf) *(5-slide PDF export)*
- [docs/presentation.pptx](docs/presentation.pptx) *(5-slide PowerPoint deck)*
