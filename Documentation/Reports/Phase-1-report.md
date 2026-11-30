# Phase 1 – Core Watchdog Implementation

## 1. Introduction

### 1.1 Purpose of this document

This document describes the design and implementation of **Phase 1** of the *Watchdog Application*. Phase 1 focuses on building a reliable and testable core monitoring service capable of detecting error conditions and prolonged log inactivity (silence) in real time.

The purpose of this document is to:

* Explain what functionality was implemented in Phase 1
* Justify architectural and design decisions
* Demonstrate traceability between requirements, implementation, and tests
* Provide a clear foundation for subsequent development phases


---

### 1.2 Scope of Phase 1

**In scope for Phase 1:**

* Recursive monitoring of configured log directories
* Incremental reading of log files (no rescanning)
* Detection of error keywords in log content
* Detection of prolonged log inactivity (silence)
* In-memory runtime state tracking
* Event-driven console output
* Unit testing of core logic using Arrange–Act–Assert (AAA)

**Explicitly out of scope for Phase 1:**

* Persistent storage (database)
* External notifications (e.g. Microsoft Teams)
* Web-based dashboard or UI
* Configuration hot reload
* Administrative actions (reset, acknowledge)

The exclusion of these features is intentional and supports a phased development approach.

---

## 2. Phase 1 Objectives

The primary objective of Phase 1 is to deliver a **stable and extensible core detection engine** that can operate autonomously and serve as the foundation for future features.

This phase directly supports the following requirements from the analysis document:

* **FR-001** – Log scanning for error indicators
* **FR-002** – Recursive monitoring of log directories
* **FR-003** – Real-time detection of errors and silence (partial)
* **NFR-001** – Performance
* **NFR-004** – Maintainability and modularity

---

## 3. Architectural Overview (Phase 1)

### 3.1 Architectural Style

Phase 1 follows a **modular, event-driven architecture**. Each responsibility is isolated in its own module, ensuring loose coupling and high cohesion. The architecture avoids premature integration with external systems, allowing the core logic to remain deterministic and easily testable.

The system operates as a background service consisting of:

* A file system observer
* A parsing layer
* A state management layer
* An event emission mechanism

---

### 3.2 Module Overview

| Module         | Responsibility                                          |
| -------------- | ------------------------------------------------------- |
| `app.py`       | Application bootstrap and main runtime loop             |
| `core.monitor` | File system event handling and incremental file reading |
| `core.parser`  | Pure log line parsing and keyword detection             |
| `core.state`   | Runtime state tracking and event emission               |
| `core.events`  | Domain event definitions                                |
| `utils`        | Shared helper utilities                                 |

This structure aligns with the C3 Component Diagram defined in the analysis.

---

## 4. Core Functional Components

### 4.1 Folder Monitoring

Folder monitoring is implemented using the Python `watchdog` library. The application recursively observes configured directories and reacts to file modification events.

Key characteristics:

* Subdirectories and newly created log files are detected automatically
* Only modified files trigger processing
* Monitoring operates continuously without requiring application restarts

This approach satisfies **FR-002** and ensures efficient, real-time operation.

---

### 4.2 Log Parsing

Log parsing is implemented as a pure function that evaluates individual log lines against a configurable list of error keywords.

Design characteristics:

* Stateless and side-effect free
* Easy to extend with regular expressions in future phases
* Fully unit tested

By separating parsing logic from file I/O, testability and maintainability are significantly improved.

---

### 4.3 State Tracking

Runtime state is managed centrally within the `WatchdogState` component. This state includes:

* File read positions
* Last activity timestamps per file
* Silence tracking flags
* In-memory event storage

State tracking ensures that:

* Log files are processed incrementally
* Duplicate detections are avoided
* Silence conditions are detected reliably

Although state is stored in memory during Phase 1, it is designed to be replaceable by a persistent storage layer in later phases.

---

### 4.4 Silence Detection

Silence detection is implemented as a time-based rule. If no new log activity is detected for a configured duration, the system emits a silence event.

Key design decisions:

* Silence is evaluated periodically, not during file I/O
* Each silence event is triggered only once per silence period
* Silence state is reset upon new activity

This functionality directly implements **FR-003** and **UC-010**.

---

## 5. Event-Driven Design

Instead of directly triggering side effects such as notifications or database writes, the system emits **domain events**:

* `ErrorEvent`
* `SilenceEvent`

These events represent facts that occurred within the system. Event-driven design provides the following advantages:

* Loose coupling between detection logic and output handling
* Improved testability
* Straightforward integration with future persistence, notification, and UI layers

---

## 6. Runtime Flow (Phase 1)

The runtime flow of Phase 1 is as follows:

1. The application loads configuration and initializes state
2. The folder observer starts monitoring configured paths
3. File modifications trigger incremental log parsing
4. Error or silence conditions emit domain events
5. Events are processed and logged to the console

This flow is deterministic and does not rely on asynchronous callbacks beyond file system notifications.

---

## 7. Testing Strategy

### 7.1 Testing Approach

Phase 1 uses **unit testing** to validate core logic in isolation. All tests follow the **Arrange–Act–Assert (AAA)** pattern.

Testing focuses on:

* Correctness of logic
* Deterministic behavior
* Edge cases

File system behavior and external integrations are intentionally excluded from unit tests.

---

### 7.2 Tested Components

The following components are covered by unit tests:

* Log parser keyword detection
* File state initialization
* State transitions
* Silence detection logic
* Domain event creation

This ensures a high degree of confidence in the correctness of the core logic.

---

## 8. Traceability Matrix (Phase 1)

| Requirement ID | Description                            | Phase 1 Coverage                  |
| -------------- | -------------------------------------- | --------------------------------- |
| FR-001         | Log scanning for error indicators      | Implemented & tested              |
| FR-002         | Recursive log monitoring               | Implemented                       |
| FR-003         | Real-time detection (errors & silence) | Partially implemented             |
| FR-004         | Notifications                          | Not in scope                      |
| FR-005         | Configurable parameters                | Partially implemented             |
| FR-006         | Log archiving                          | Not in scope                      |
| FR-007         | Detection reset                        | Not in scope                      |
| NFR-001        | Performance                            | Addressed by design               |
| NFR-004        | Maintainability                        | Addressed by modular architecture |

---

## 9. Limitations of Phase 1

The following limitations are known and intentional:

* No persistence across restarts
* No external notification delivery
* No graphical user interface
* Configuration changes require restart

These limitations are addressed in subsequent phases.

---

## 9A. Code Examples (Phase 1)

This section highlights selected code excerpts from Phase 1 of the Watchdog Application. The purpose of these examples is to demonstrate code quality, architectural alignment, and HBO-level software engineering practices. The snippets shown are representative and focus on clarity rather than completeness.

---

### 9A.1 Domain Events (Event-Driven Design)

The Watchdog Application uses immutable domain events to decouple detection logic from output handling. Events represent facts that occurred within the system.

```python
from dataclasses import dataclass


@dataclass(frozen=True)
class ErrorEvent:
    timestamp: float
    path: str
    line: str
    keyword: str


@dataclass(frozen=True)
class SilenceEvent:
    timestamp: float
    path: str
    silence_threshold: int
```

**Design rationale:**

* Immutability ensures events cannot be altered after creation
* Clear data contracts between system components
* Events can be reused by persistence, notifications, and UI layers

---

### 9A.2 Centralised State Management

The `WatchdogState` component encapsulates all runtime state and emits events without performing side effects.

```python
class WatchdogState:
    def __init__(self, silence_threshold_seconds: int = 300):
        self.silence_threshold = silence_threshold_seconds
        self.files = {}
        self._silence_active = {}
        self.events = []

    def update_activity(self, path: str) -> None:
        file_state = self.get_file_state(path)
        file_state.last_activity = time.time()
        self._silence_active[path] = False

    def check_for_silence(self) -> list[str]:
        now = time.time()
        newly_silent = []

        for path, file_state in self.files.items():
            if now - file_state.last_activity > self.silence_threshold:
                if not self._silence_active.get(path, False):
                    self._silence_active[path] = True
                    self.events.append(
                        SilenceEvent(now, path, self.silence_threshold)
                    )
                    newly_silent.append(path)

        return newly_silent
```

**Design rationale:**

* Single responsibility for runtime state
* Deterministic, testable logic
* Designed to be replaced by persistent storage in later phases

---

### 9A.3 Incremental Log Processing

Log files are processed incrementally to ensure performance and scalability.

```python
with open(path, "r", encoding="utf-8", errors="ignore") as f:
    f.seek(file_state.position)

    for line in f:
        self.state.update_activity(path)

        for keyword in self.keywords:
            if keyword in line:
                self.state.emit_error_event(path, line.strip(), keyword)

    file_state.position = f.tell()
```

**Design rationale:**

* Avoids rescanning large log files
* Supports continuous operation
* Meets performance requirements for large logs

---

### 9A.4 Unit Testing Using Arrange–Act–Assert

Core logic is verified using unit tests that follow the Arrange–Act–Assert pattern.

```python
def test_silence_detected_after_threshold():
    # Arrange
    state = WatchdogState(silence_threshold_seconds=1)
    path = "/logs/app.log"
    state.get_file_state(path)
    state.files[path].last_activity = time.time() - 2

    # Act
    silent_paths = state.check_for_silence()

    # Assert
    assert path in silent_paths
```

**Design rationale:**

* Clear separation of test phases
* No dependency on filesystem or external services
* Fast and deterministic test execution

---

## 10. Conclusion

Phase 1 successfully delivers a stable, modular, and extensible core watchdog service. The system is capable of real-time error and silence detection while maintaining high testability and architectural clarity.

The design choices made in this phase ensure that future functionality—such as persistence, notifications, and a web dashboard—can be added without refactoring the core detection logic.
