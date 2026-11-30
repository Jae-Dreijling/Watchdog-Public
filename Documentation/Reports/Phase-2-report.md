# Phase 2 – Persistence & Event Handling Implementation

## 1. Introduction

This document describes the **implementation of Phase 2** of the Watchdog Application. Phase 2 builds upon the event-driven core developed in Phase 1 and introduces **persistent storage** using SQLite. The goal of this phase is to make the system restart-safe, auditable, and ready for notifications and user interfaces.

This report complements:

* *Phase 1 – Core Watchdog Implementation*
* *Phase 2 – Persistence & Event Handling Design*

---

## 2. Objectives of Phase 2

The objectives defined in the Phase 2 design were:

* Persist detected events (errors and silence)
* Persist file monitoring state (file positions and activity timestamps)
* Ensure restart-safe operation
* Maintain strict separation between core logic and infrastructure
* Verify persistence behavior through integration testing

All objectives were successfully achieved.

---

## 3. Architectural Decisions

### 3.1 Persistence as Infrastructure

Persistence was deliberately treated as **infrastructure**, not as part of the core business logic. Core components such as log monitoring, parsing, and silence detection remain unaware of SQLite or SQL statements.

All database interaction is encapsulated in a dedicated persistence layer and accessed via repositories.

---

### 3.2 Repository Pattern

The repository pattern was applied to decouple the application logic from the database implementation. This provides the following benefits:

* Core logic remains database-agnostic
* SQLite can be replaced without refactoring detection logic
* Persistence logic is isolated and testable

Repositories implemented in this phase:

* `SQLiteEventRepository`
* `SQLiteFileStateRepository`

---

## 4. SQLite Data Model

SQLite was selected due to its lightweight nature and suitability for a single-service deployment.

### 4.1 Events Table

The `events` table stores all detected events emitted by the system.

> *(Screenshot removed from the public version: DB Browser for SQLite – events table showing persisted ErrorEvent and SilenceEvent records)*

Stored fields include:

* Event type
* Timestamp
* Log file path
* Error message or silence description
* Active state

This table provides the foundation for audit trails, notifications, and UI history views.

---

### 4.2 File State Table

The `file_state` table stores per-file monitoring state.

> *(Screenshot removed from the public version: DB Browser for SQLite – file_state table showing persisted file positions)*

Persisted fields:

* Log file path
* Last read position
* Last activity timestamp

This enables the application to resume monitoring from the correct position after a restart.

---

## 5. Database Connection Management

During Phase 2 implementation, careful handling of database connection lifecycles was required. A **context manager** was used to guarantee proper resource management and transaction safety.

All database interactions occur within controlled connection scopes, ensuring:

* Connections are always closed
* Transactions are consistently committed
* Resource leaks are avoided

This approach improves reliability and robustness.

---

## 6. Integration with Phase 1 Core

Phase 2 integrates with the Phase 1 core as follows:

* Core components emit domain events as before
* The application entry point (`app.py`) persists events using repositories
* File positions are periodically persisted
* File positions are restored on application startup

No changes were required to:

* Folder monitoring logic
* Log parsing logic
* Silence detection logic

This confirms that the Phase 1 architecture was extensible without refactoring.

---

## 7. Restart Safety Verification

Restart safety was manually verified by:

1. Running the Watchdog Application
2. Triggering log events
3. Stopping the application
4. Restarting the application
5. Appending new log lines

Previously processed log lines were not reprocessed after restart, confirming correct persistence of file positions.

---

## 8. Integration Testing

### 8.1 Testing Strategy

Phase 2 introduced **integration tests** to validate persistence behavior using a real SQLite database. Temporary databases were used to ensure isolation and repeatability.

Integration tests verified:

* Event persistence
* File state persistence
* Update behavior on file position conflicts

---

### 8.2 Test Coverage

The following persistence scenarios were covered:

* Saving and retrieving error events
* Saving and retrieving silence events
* Updating existing file state records
* Loading file state after simulated restart

These tests complement the unit tests developed in Phase 1.

---

## 9. Traceability to Requirements

| Requirement ID | Description         | Phase 2 Coverage          |
| -------------- | ------------------- | ------------------------- |
| FR-001         | Log scanning        | File position persistence |
| FR-003         | Real-time detection | Durable event handling    |
| FR-004         | Notifications       | Data foundation           |
| FR-007         | Detection reset     | Persistent active events  |
| NFR-002        | Reliability         | Restart-safe operation    |
| NFR-004        | Maintainability     | Repository pattern        |

---

## 10. Limitations of Phase 2

The following features remain out of scope for Phase 2:

* External notifications (Microsoft Teams)
* Web-based dashboard
* User-triggered actions (reset, acknowledge)
* Configuration hot reload

These limitations are intentional and addressed in subsequent phases.

---

## 11. Conclusion

Phase 2 successfully transforms the Watchdog Application into a **durable and auditable monitoring system**. By introducing SQLite persistence through a repository pattern, the application now supports restart-safe monitoring and historical event storage.

The architecture remains modular and extensible, enabling the seamless introduction of notifications and user interfaces in the following phases without refactoring core detection logic.
