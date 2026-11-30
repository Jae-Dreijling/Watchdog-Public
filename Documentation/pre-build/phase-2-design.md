# Phase 2 – Persistence & Event Handling Design

## 1. Introduction

This document describes the **design for Phase 2** of the Watchdog Application. Phase 2 introduces persistent storage and structured event handling while deliberately excluding user interfaces and external notification delivery.

Phase 2 builds directly on the event-driven core established in Phase 1 and focuses on making the system **durable, auditable, and restart-safe**.

---

## 2. Objectives of Phase 2

The primary objectives of Phase 2 are:

* Persist detected events (errors and silence) for audit and history
* Persist file monitoring state to allow safe restarts
* Prepare the system for notifications and UI without refactoring core logic
* Maintain high testability and modularity

Phase 2 explicitly supports the following requirements:

* **FR-001** – Log scanning (persistence of detected errors)
* **FR-003** – Real-time detection (durable event handling)
* **FR-007** – Detection reset (data foundation)
* **NFR-002** – Reliability
* **NFR-004** – Maintainability

---

## 3. Architectural Overview (Phase 2)

### 3.1 Role of Persistence

In Phase 1, runtime state and events exist only in memory. This means all state is lost on application restart. Phase 2 introduces a persistence layer to ensure:

* Error and silence events are retained for later inspection
* File read positions can be restored after restart
* Historical data is available for dashboards and audits

Persistence is treated as **infrastructure**, not business logic.

---

### 3.2 Architectural Pattern

Phase 2 introduces a **Repository Pattern** between the core detection logic and the database.

Key principles:

* Core logic remains database-agnostic
* Repositories encapsulate all SQL operations
* Domain events remain unchanged

This ensures minimal coupling between the watchdog core and SQLite.

---

## 4. Data Model Design (SQLite Schema)

SQLite is selected as the persistence technology due to its lightweight nature, portability, and suitability for single-service deployments.

### 4.1 Table: `events`

Stores all detected events emitted by the system.

| Column       | Type    | Description                       |
| ------------ | ------- | --------------------------------- |
| `id`         | INTEGER | Primary key                       |
| `timestamp`  | REAL    | Event timestamp (epoch)           |
| `event_type` | TEXT    | `ERROR` or `SILENCE`              |
| `path`       | TEXT    | Log file path                     |
| `message`    | TEXT    | Error line or silence description |
| `keyword`    | TEXT    | Triggering keyword (nullable)     |
| `active`     | INTEGER | Indicates unresolved state (1/0)  |

---

### 4.2 Table: `file_state`

Stores per-file monitoring state.

| Column          | Type    | Description             |
| --------------- | ------- | ----------------------- |
| `path`          | TEXT    | Primary key             |
| `position`      | INTEGER | Last read byte offset   |
| `last_activity` | REAL    | Last activity timestamp |

---

### 4.3 Table: `monitored_paths`

Defines which paths are actively monitored and their settings.

| Column              | Type    | Description                  |
| ------------------- | ------- | ---------------------------- |
| `path`              | TEXT    | Primary key                  |
| `enabled`           | INTEGER | Monitoring enabled (1/0)     |
| `silence_threshold` | INTEGER | Silence threshold in seconds |

This table enables future pause/resume and per-path configuration.

---

## 5. Repository Pattern Design

### 5.1 Repository Responsibilities

Repositories act as an abstraction layer between core logic and SQLite.

Responsibilities include:

* Saving events
* Querying historical events
* Loading and storing file state
* Managing monitored path configuration

---

### 5.2 Example Repository Interfaces

```python
class EventRepository:
    def save_event(self, event):
        pass

    def list_events(self, active_only: bool = False):
        pass


class FileStateRepository:
    def load_all(self):
        pass

    def save(self, path: str, position: int, last_activity: float):
        pass
```

The core watchdog logic will depend only on these interfaces, not on SQLite-specific implementations.

---

## 6. Integration with Existing Core (Phase 1)

Phase 2 integrates with Phase 1 as follows:

* `WatchdogState` emits events as before
* The main runtime loop forwards events to the repository layer
* File state updates are persisted periodically or on change

No changes are required to:

* Folder monitoring
* Log parsing
* Silence detection logic

---

## 7. Testing Strategy (Phase 2)

Phase 2 introduces **integration-level tests** for persistence components.

Testing approach:

* Use a temporary SQLite database per test run
* Verify correct storage and retrieval of events
* Verify file state persistence across simulated restarts

Core logic remains unit tested as established in Phase 1.

---

## 8. Traceability Preview (Phase 2)

| Requirement ID | Description         | Phase 2 Contribution                    |
| -------------- | ------------------- | --------------------------------------- |
| FR-001         | Log scanning        | Persistent storage of detected errors   |
| FR-003         | Real-time detection | Durable event handling                  |
| FR-007         | Detection reset     | Enables reset by tracking active events |
| FR-004         | Notifications       | Provides data source                    |
| UI History     | Error history       | Provides persistent event data          |

---

## 9. Out of Scope for Phase 2

The following features are intentionally excluded:

* Microsoft Teams notifications
* Web dashboard
* Configuration hot reload
* User-triggered actions

These features are addressed in subsequent phases.

---

## 10. Conclusion

Phase 2 introduces a persistence layer that transforms the Watchdog Application from a transient monitoring tool into a durable and auditable system. By applying the repository pattern and maintaining strict separation of concerns, this phase prepares the application for notifications, user interfaces, and administrative actions without requiring changes to the core detection logic.
