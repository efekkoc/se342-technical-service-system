# Jira Project Plan

**Project:** Technical Service & Repair Tracking (`TSTS`)  
**URL:** https://efekoc12345.atlassian.net/jira/software/projects/TSTS/boards/34/backlog  
**Owner:** Turgut Efekan Koç  

---

## Sprint Structure (5 Sprints — 1 per Epic)

| Sprint | Goal | Scope |
| :--- | :--- | :--- |
| **Sprint 1: Requirements & Scope** | Define `FR-01..FR-08`, `NFR-01..NFR-03`, scope, and assumptions | `TSTS-1` (2 Stories, 4 Tasks) |
| **Sprint 2: UML Modeling** | Create Use Case and Sequence diagrams aligned with requirements | `TSTS-24` (2 Stories, 4 Tasks) |
| **Sprint 3: Database Design & SQL** | Design ERD and run `schema.sql`, `seed.sql`, `queries.sql` on SQLite | `TSTS-2` (2 Stories, 4 Tasks) |
| **Sprint 4: Static Testing & Review** | Document 4 static methods and log 2 evidenced inspection findings | `TSTS-3` (2 Stories, 4 Tasks) |
| **Sprint 5: Presentation & Submission** | Prepare 5-slide presentation, README, and verify deliverables | `TSTS-25` (2 Stories, 4 Tasks) |

---

## Balanced Work Breakdown (5 Epics, 10 Stories, 20 Tasks)

Each Epic contains **2 Stories** and **4 Tasks** (35 items total):

| Key | Type | Summary | Parent | Priority | Assignee |
| :--- | :--- | :--- | :--- | :--- | :--- |
| **TSTS-1** | Epic | Requirements Analysis and Scope | — | Highest | Koc |
| TSTS-4 | Story | Define Functional and Non-Functional Requirements | TSTS-1 | Highest | Koc |
| TSTS-26 | Story | Define Scope, Assumptions, and Acceptance Criteria | TSTS-1 | High | Koc |
| TSTS-5 | Task | Write FR-01..FR-08 Functional Requirements and Criteria | TSTS-1 | Highest | Koc |
| TSTS-6 | Task | Write NFR-01..NFR-03 Measurable Requirements | TSTS-1 | High | Koc |
| TSTS-30 | Task | Separate Midterm Scope from Final Scope | TSTS-1 | High | Koc |
| TSTS-31 | Task | Review Requirement Testability Criteria | TSTS-1 | Medium | Koc |
| **TSTS-24** | Epic | System Modeling and UML Diagrams | — | High | Koc |
| TSTS-7 | Story | Model UML Use Case and Sequence Diagrams | TSTS-24 | High | Koc |
| TSTS-27 | Story | Verify UML Notation and Requirement Consistency | TSTS-24 | High | Koc |
| TSTS-8 | Task | Draw Use Case Diagram (Actors and Interactions) | TSTS-24 | High | Koc |
| TSTS-9 | Task | Draw Sequence Diagram (Request to Quote Decision) | TSTS-24 | Highest | Koc |
| TSTS-32 | Task | Refine System Boundary and <<include>> Relations | TSTS-24 | Medium | Koc |
| TSTS-33 | Task | Add Activation Bars and Guard Conditions to Sequence Diagram | TSTS-24 | High | Koc |
| **TSTS-2** | Epic | Database Design (ERD) and SQL | — | High | Koc |
| TSTS-10 | Story | Design Relational ERD and Data Integrity Rules | TSTS-2 | Highest | Koc |
| TSTS-12 | Story | Implement Runnable SQLite Database and Queries | TSTS-2 | High | Koc |
| TSTS-11 | Task | Draw ERD Entities, PK/FK Relations, and Constraints | TSTS-2 | Highest | Koc |
| TSTS-19 | Task | Design FR-04 Trigger and Performance Indexes | TSTS-2 | High | Koc |
| TSTS-13 | Task | Write and Test schema.sql and seed.sql | TSTS-2 | Highest | Koc |
| TSTS-14 | Task | Write queries.sql (2 Queries) and Save Outputs | TSTS-2 | High | Koc |
| **TSTS-3** | Epic | Static Testing and Review | — | Medium | Koc |
| TSTS-15 | Story | Perform Static Review and Apply Fixes | TSTS-3 | High | Koc |
| TSTS-28 | Story | Document Four Static Review Methods | TSTS-3 | Medium | Koc |
| TSTS-16 | Task | Run Inspection and Log 2 Evidenced Findings | TSTS-3 | High | Koc |
| TSTS-20 | Task | Apply Fixes to Schema/ERD and Verify Evidence | TSTS-3 | High | Koc |
| TSTS-34 | Task | Write Role and Artifact Definitions for 4 Review Methods | TSTS-3 | Medium | Koc |
| TSTS-35 | Task | Prepare Schema and ERD Inspection Checklist | TSTS-3 | High | Koc |
| **TSTS-25** | Epic | Midterm Presentation and Submission Prep | — | Medium | Koc |
| TSTS-17 | Story | Prepare 5-Slide Midterm Presentation and README | TSTS-25 | Medium | Koc |
| TSTS-29 | Story | Verify Outputs and Final Submission Package | TSTS-25 | Medium | Koc |
| TSTS-18 | Task | Draft 5-Slide Presentation (6 Min) and README.md | TSTS-25 | Medium | Koc |
| TSTS-21 | Task | Check Submission Checklist and Jira Access | TSTS-25 | Medium | Koc |
| TSTS-36 | Task | Re-run SQLite Queries and Verify FR-04 Trigger | TSTS-25 | High | Koc |
| TSTS-37 | Task | Final Check on Presentation Timing (6 Min) and Files | TSTS-25 | Medium | Koc |
