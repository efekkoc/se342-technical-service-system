# UML Diagrams — Technical Service & Repair Tracking System

## 1. Use Case Diagram

![Use Case Diagram](diagrams/use-case-diagram.svg)

### Actors
1. **Customer:** Submits a service request (`FR-01`), approves (`FR-04`) or rejects (`FR-05`) a price quote.
2. **Service Clerk:** Assigns an open request to a technician (`FR-02`), monitors pending quotes (`FR-08`), and delivers the repaired device (`FR-06`).
3. **Technician:** Views assigned open requests (`FR-07`), inspects the device and prepares a quote (`FR-03`), and performs the repair (`FR-04`, `FR-06`).

```mermaid
flowchart LR
    C["Customer"]
    SC["Service Clerk"]
    T["Technician"]

    subgraph SYS["Technical Service & Repair Tracking System"]
        UC1(["Open Service Request (FR-01)"])
        UC2(["Assign Technician (FR-02)"])
        UC3(["Prepare Price Quote (FR-03)"])
        UC4(["Approve Quote (FR-04)"])
        UC5(["Reject Quote (FR-05)"])
        UC6(["Perform Repair (FR-04, FR-06)"])
        UC7(["Deliver Device (FR-06)"])
        UC8(["List Assigned Open Requests (FR-07)"])
        UC9(["List Pending Quotes (FR-08)"])
        UC10(["Filter Service Requests Report (FR-09, FR-10)"])
    end

    C --- UC1
    C --- UC4
    C --- UC5

    SC --- UC2
    SC --- UC7
    SC --- UC9
    SC --- UC10

    T --- UC3
    T --- UC6
    T --- UC8
```

---

## 2. Sequence Diagram (Request Submission to Quote Decision)

![Sequence Diagram](diagrams/sequence-diagram.svg)

This diagram models the flow from opening a service request through the customer's quote decision (`FR-01` through `FR-05`), including both approval and rejection branches.

```mermaid
sequenceDiagram
    autonumber
    actor Customer
    actor Clerk as Service Clerk
    actor Tech as Technician
    participant System as Service System
    participant DB as Database

    %% 1. Open Request (FR-01)
    Customer->>+System: submitRequest(deviceInfo, issueDescription)
    System->>+DB: insertServiceRequest(status='OPEN')
    DB-->>-System: request_id
    System-->>-Customer: requestCreated(request_id, status='OPEN')

    %% 2. Assign Technician (FR-02)
    Clerk->>+System: assignTechnician(request_id, technician_id)
    System->>+DB: updateTechnicianAndStatus(status='ASSIGNED')
    DB-->>-System: updated
    System-->>-Clerk: assignmentConfirmed(status='ASSIGNED')

    %% 3. Inspect & Quote (FR-03)
    Tech->>+System: createQuote(request_id, inspectionNotes, estimatedCost)
    System->>+DB: insertQuote(status='PENDING_APPROVAL') & updateRequest(status='QUOTED')
    DB-->>-System: quote_id
    System-->>Tech: quoteSaved(quote_id, status='PENDING_APPROVAL')
    System-->>-Customer: presentQuote(quote_id, estimatedCost, inspectionNotes)

    %% 4. Customer Decision (FR-04 / FR-05)
    alt [Customer approves quote (FR-04)]
        Customer->>+System: approveQuote(quote_id)
        System->>+DB: updateQuote(status='APPROVED', decided_at=NOW)
        DB-->>-System: approved
        System-->>-Customer: quoteApproved(status='APPROVED')

        Tech->>+System: startRepair(request_id)
        System->>+DB: verifyApprovedQuote(request_id) & updateRequest(status='IN_REPAIR')
        DB-->>-System: statusUpdated('IN_REPAIR')
        System-->>-Tech: repairStarted(status='IN_REPAIR')
    else [Customer rejects quote (FR-05)]
        Customer->>+System: rejectQuote(quote_id)
        System->>+DB: updateQuote(status='REJECTED') & updateRequest(status='CLOSED_REJECTED')
        DB-->>-System: closed
        System-->>Customer: requestClosed(status='CLOSED_REJECTED')
        System-->>-Tech: quoteRejectedNotice(noRepair)
    end
```
