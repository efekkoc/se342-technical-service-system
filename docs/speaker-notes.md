# English Speaker Notes — SE 342 Midterm Presentation (6–7 Minutes)

**Presenter:** Turgut Efekan Koç (220706050)  
**Project:** Technical Service & Repair Tracking System (`TSTS`)  

---

## Slide 1: Project Flow & Requirements (~1 min)
> "Hello everyone, I am Turgut Efekan Koç, and today I will present my SE 342 midterm project: the Technical Service & Repair Tracking System.
>
> Let's start with the core workflow. A customer submits a service request for a faulty device, which starts in the `OPEN` status. A service clerk then assigns the request to an active technician, moving it to `ASSIGNED`. The technician inspects the device and prepares a price quote (`QUOTED`). From here, there is a strict decision point: if the customer approves the quote, the repair begins (`IN_REPAIR`) and once finished, the device is delivered (`DELIVERED`). However, if the customer rejects the quote, no repair starts and the request closes immediately as `CLOSED_REJECTED`.
>
> To cover this end-to-end, I defined 8 functional requirements (`FR-01` to `FR-08`) and 3 measurable non-functional requirements (`NFR-01` to `NFR-03`) covering 100% constraint enforcement, query response under 100 milliseconds with indexes, and ISO-8601 timestamp consistency. UI and dynamic tests are left out of scope for the final."

---

## Slide 2: Jira Project Plan (`TSTS`) (~1 min)
> "Next is the Jira project plan under the `TSTS` project. I organized the work into 5 Sprints and 5 Epics: Requirements Analysis, UML Modeling, Database Design and SQL, Static Testing, and Presentation & Submission.
>
> Every Epic is balanced with 2 Stories and 4 Tasks, giving 35 active items in total, all assigned, scheduled with due dates, and linked to requirement IDs (`FR-*` and `NFR-*`). Priorities are also distributed realistically across Highest, High, Medium, Low, and Lowest rather than marking everything as High. Finally, our vector diagrams (`use-case-diagram.svg`, `sequence-diagram.svg`, `erd-diagram.svg`) and presentation files are attached directly to their corresponding Jira tasks, and all 35 items are completed."

---

## Slide 3: Key Design Decision — UML & ERD (~1.5 min)
> "Moving to our key design decisions in UML and ERD.
>
> On the UML side, in the Use Case diagram I kept stick-figure actors outside the system boundary and modeled high-level user goals inside the ovals without splitting them into low-level UI steps. In the Sequence diagram, the most important part is the `alt` combined fragment for the customer's quote decision: it explicitly separates the approval path (`APPROVED` leading to `IN_REPAIR`) from the rejection path (`REJECTED` leading to `CLOSED_REJECTED`), including the database verification step before repair can start.
>
> On the database side, I enforced the core business rule `FR-04`—that repair cannot start without an approved quote—directly in SQLite rather than leaving it only to application code. I used a `UNIQUE` constraint on `service_quotes.request_id` so each request has at most one quote, modeled `technician_id` as an optional `0..1` relationship when a request is `OPEN`, and added a `BEFORE UPDATE` trigger (`trg_prevent_repair_without_approved_quote`) that aborts any transition to `IN_REPAIR` if no `APPROVED` quote exists."

---

## Slide 4: Runnable SQLite Database & Query Outputs (~1.5 min)
> "Here are the results from running `schema.sql`, `seed.sql`, and `queries.sql` on a fresh SQLite 3 database with foreign keys enabled.
>
> First, I defined open request statuses in the README as `OPEN`, `ASSIGNED`, `QUOTED`, `IN_REPAIR`, and `REPAIR_COMPLETED`, while `DELIVERED` and `CLOSED_REJECTED` are closed.
>
> In Query 1 (`FR-07`), we list open requests assigned to Technician 1, Ahmet Yilmaz. It returns 3 open requests—request 2 (`ASSIGNED`), request 3 (`QUOTED`), and request 4 (`IN_REPAIR`)—while request 6 is properly excluded because it is already `DELIVERED`.
>
> In Query 2 (`FR-08`), we list all price quotes awaiting customer decision (`PENDING_APPROVAL`). It returns Quote 1 for Ceren Yildiz's MacBook Air M2 at 4250.0 and Quote 2 for Burak Sahin's Galaxy Tab S9 at 3600.0."

---

## Slide 5: Static Testing Finding & LLM Verification (~1–1.5 min)
> "Finally, for static testing, I documented all four review methods—Informal Review, Walkthrough, Technical Review, and Inspection—and applied a formal Inspection to the requirements, ERD, and `schema.sql`.
>
> I logged two findings and fixed both. First, the initial schema only checked valid status names and didn't block `IN_REPAIR` without an approved quote; adding the `FR-04` trigger fixed this, and I verified it by attempting to set `request_id = 3` to `IN_REPAIR`, which SQLite rejected with our `FR-04 violation` error. Second, the initial ERD showed the technician relationship as mandatory `1` instead of optional `0..1`, and `schema.sql` was missing `CHECK` constraints for `technician_id` and `delivered_at`; both were corrected.
>
> Regarding LLM usage, I personally verified and corrected the outputs: I checked Jira's localized issue types, rebalanced all 5 Epics and priorities, fixed an XML `--` comment syntax bug in `erd-diagram.svg`, and ran all SQL scripts from scratch on `sqlite3` to verify the query outputs and trigger behavior. Thank you, I'm ready for any questions."
