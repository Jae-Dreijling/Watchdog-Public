# Phase 3 – Notifications (Microsoft Teams) Implementation

## 1. Introduction

This document describes the **implementation of Phase 3** of the Watchdog Application. Phase 3 introduces an external notification mechanism to inform administrators when error, silence, or system lifecycle events are detected.

This phase builds directly on:

- **Phase 1** – Core detection and event emission  
- **Phase 2** – Persistence and restart-safe event handling  

The focus of Phase 3 is **reliable, decoupled notification delivery** and improved **operational observability**, without impacting core detection logic.

---

## 2. Objectives of Phase 3

The objectives defined for Phase 3 were:

- Deliver notifications for error and silence events
- Integrate with Microsoft Teams using a webhook-based approach
- Prevent alert flooding through throttling
- Ensure reliability through retry mechanisms
- Preserve separation of concerns between detection and notification logic
- Make the operational state of the Watchdog itself observable

All objectives were achieved within the constraints of the development environment.

---

## 3. Architectural Design Recap

### 3.1 Notifications as an Output Concern

Notifications are treated as an **output channel**, not as part of the core business logic. The Watchdog Application emits domain events, which are then consumed by a dedicated notification layer.

This ensures that:

- Detection logic remains unchanged
- Notification channels can be replaced or disabled
- Future channels (e-mail, dashboards) can be added without refactoring

---

### 3.2 Component Overview

The notification layer is composed of the following components:

| Component        | Responsibility                                         |
|------------------|--------------------------------------------------------|
| `Notifier`       | Orchestrates notification delivery and throttling      |
| `TeamsClient`    | Handles HTTP communication and retry logic             |
| `TeamsFormatter`| Formats domain events into Teams-compatible payloads   |
| `ConsoleClient`  | Fallback client for development without webhook access |

Each component has a single, clearly defined responsibility.

---

## 4. Microsoft Teams Integration Strategy

### 4.1 Webhook-Based Integration

Microsoft Teams notifications are implemented using a webhook-based interface. Domain events are serialized into JSON payloads and delivered via HTTP POST requests.

Due to organizational permission constraints, classic Teams Incoming Webhooks were not initially available. To address this limitation, the design supports:

- Power Automate (Workflow) webhooks when available
- A fallback console-based notification client

This approach preserves the webhook architecture while allowing development and testing to continue uninterrupted.

---

### 4.2 Fallback Notification Mechanism

When no Teams webhook URL is configured, the system automatically falls back to a console-based notification client.

This client implements the same interface as the Teams client, ensuring:

- Identical control flow
- No conditional logic in the core runtime loop
- Seamless replacement once webhook access becomes available

---

## 5. Reliability Mechanisms

### 5.1 Throttling

To prevent alert flooding, the `Notifier` enforces throttling based on:

- Maximum number of notifications
- A sliding time window

This ensures that administrators receive actionable alerts without excessive repetition during failure scenarios.

---

### 5.2 Retry Strategy

The Teams client implements retry logic with exponential backoff. If a notification fails to deliver:

- The system retries a configurable number of times
- Delays between retries increase progressively
- Persistent failures do not crash the application

All events remain persisted in the database for later inspection.

---

## 6. Configuration and Dependency Management

Notification endpoints are configured externally using a webhook URL loaded from the configuration file. This allows notification targets to be changed without modifying application code.

Static analysis tools were used during development to detect unused variables and missing dependencies early, improving code clarity and reliability.

External dependencies, such as the HTTP client library, are explicitly managed through the project’s dependency file to ensure reproducible environments.

---

## 7. Lifecycle Event Handling

During Phase 3, the notification model was extended beyond error and silence detection to include **system lifecycle events**. These events provide visibility into the operational state of the Watchdog itself and ensure that monitoring failures are observable.

The following lifecycle events are explicitly modeled and emitted:

- **STARTUP** – emitted when the Watchdog service starts successfully  
- **SHUTDOWN** – emitted when the service is stopped manually  
- **CRASH** – emitted when an unhandled exception causes the service to terminate  

Lifecycle events are treated as first-class domain events and follow the same persistence and notification pipeline as error and silence events.

### 7.1 Immediate Event Flushing

Unlike runtime detection events, lifecycle events are flushed **synchronously** at the moment they occur. This design ensures that:

- Shutdown notifications are delivered reliably even during process termination
- Crash events are persisted and notified before the application exits
- No dependency exists on the main runtime loop during termination scenarios

This approach prevents race conditions during shutdown and guarantees operational transparency.

---

## 8. Operational Edge Cases and Robustness

### 8.1 Network-Based Log Files and Buffered Writes

The Watchdog Application monitors log files located on a Windows network share (SMB). During testing, it was observed that filesystem modification events may occur **before all buffered writes are flushed** to disk.

This behavior can cause newly written log lines to become readable only after a short delay or during process shutdown. To handle this reliably, log files are read incrementally using line-based reads until a stable end-of-file state is reached.

This ensures that:

- No log entries are missed
- No duplicate alerts are generated
- Buffered writes are processed once they become visible

---

### 8.2 Graceful Shutdown Behavior

When the Watchdog process is terminated (for example using Ctrl+C), pending buffered writes may be flushed by the operating system. The Watchdog handles this gracefully by:

- Emitting a SHUTDOWN lifecycle event
- Flushing all pending events synchronously
- Persisting and notifying shutdown events before termination

This behavior ensures that operators are explicitly informed when monitoring stops.

---

### 8.3 Scope and Intentional Limitations

The Watchdog does not attempt to detect log entries that are rewritten or overwritten rather than appended. The monitoring model assumes append-only log behavior, which is standard for production logging systems.

This design choice avoids duplicate alerts, supports large log files efficiently, and aligns with real-world logging practices.

---

## 9. Integration with Existing Phases

Phase 3 integrates with earlier phases as follows:

- Events are emitted by the Phase 1 core
- Events are persisted by Phase 2
- Notifications consume the same domain events without modifying them

All notification logic is wired in the application composition root, maintaining clean architectural boundaries.

---

## 10. Limitations of Phase 3

The following limitations are known and intentional:

- User acknowledgement of alerts is not implemented
- Notifications are one-way (no feedback loop)
- Web dashboard integration is deferred to Phase 4

These features are addressed in subsequent phases.

---

## 11. Traceability to Requirements

| Requirement ID | Description     | Phase 3 Coverage             |
|----------------|-----------------|------------------------------|
| FR-004         | Notifications   | Teams / webhook-based alerts |
| NFR-002        | Reliability     | Retry & throttling           |
| NFR-004        | Maintainability | Modular notification design  |

---

## 12. Conclusion

Phase 3 successfully introduces a robust and extensible notification mechanism into the Watchdog Application. By decoupling notification delivery from core detection logic and providing fallback mechanisms for constrained environments, the system remains reliable, maintainable, and adaptable.

This phase completes the external alerting and **operational observability** capabilities of the Watchdog Application and prepares the system for Phase 4, where detected and persisted events will be visualized in a web-based dashboard.
