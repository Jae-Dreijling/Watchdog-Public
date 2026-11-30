# Phase 3 – Notifications (Microsoft Teams) Design

## 1. Introduction

This document describes the **design for Phase 3** of the Watchdog Application. Phase 3 introduces **external notifications** using Microsoft Teams Incoming Webhooks. The goal of this phase is to ensure that detected issues are communicated reliably and in a controlled manner to administrators.

Phase 3 builds on:

* Phase 1 – Core Detection (event-driven monitoring)
* Phase 2 – Persistence & Event Handling (durable events)

---

## 2. Objectives of Phase 3

The primary objectives of Phase 3 are:

* Deliver notifications for detected error and silence events
* Integrate with Microsoft Teams using Incoming Webhooks
* Prevent alert flooding through throttling
* Ensure reliable delivery using retry mechanisms
* Maintain separation between detection logic and notification logic

This phase directly supports:

* **FR-004** – Notifications
* **NFR-002** – Reliability
* **NFR-004** – Maintainability

---

## 3. Architectural Positioning

### 3.1 Notifications as an Output Channel

Notifications are treated as an **output concern**, not as core business logic. The Watchdog Application emits domain events, which are then consumed by the notification layer.

This design ensures:

* Core detection logic remains unchanged
* Notifications can be disabled or replaced
* Future channels (email, Slack) could be added without refactoring

---

### 3.2 High-Level Flow

1. Core logic emits `ErrorEvent` or `SilenceEvent`
2. Events are persisted in SQLite (Phase 2)
3. Notification service selects relevant events
4. Events are formatted into Teams messages
5. Messages are delivered via webhook

---

## 4. Notification Module Design

### 4.1 Module Responsibilities

The notification layer is split into dedicated components:

| Component        | Responsibility                        |
| ---------------- | ------------------------------------- |
| `Notifier`       | High-level notification orchestration |
| `TeamsClient`    | HTTP communication with Teams webhook |
| `TeamsFormatter` | Formatting events into Teams payloads |

This separation ensures single responsibility per component.

---

### 4.2 Notifier Interface

The notifier acts as the bridge between persisted events and delivery channels.

```python
class Notifier:
    def notify(self, event):
        pass
```

The notifier is invoked by the application runtime and remains unaware of detection details.

---

## 5. Microsoft Teams Integration

### 5.1 Incoming Webhook

Microsoft Teams Incoming Webhooks accept JSON payloads via HTTP POST requests. The webhook URL is treated as a secret and is never logged or exposed.

---

### 5.2 Message Content

Each notification must include:

* Timestamp
* Event type (Error / Silence)
* Application or log source
* Error message or silence indication

Example message (conceptual):

> **Watchdog Alert**
> Error detected in `logs/app.log`
> ERROR database connection failed

---

## 6. Reliability Mechanisms

### 6.1 Retry Strategy

If delivery fails, the system retries using an incremental backoff strategy:

| Attempt | Delay      |
| ------- | ---------- |
| Retry 1 | 5 seconds  |
| Retry 2 | 15 seconds |
| Retry 3 | 60 seconds |

After repeated failure, the event remains persisted for later inspection.

---

### 6.2 Throttling

To prevent alert flooding:

* A maximum number of notifications per minute is enforced
* Events occurring in rapid succession may be grouped
* Throttling is applied per notification channel

This ensures administrators receive actionable alerts without overload.

---

## 7. Security Considerations

The following security measures are applied:

* Webhook URLs are stored in configuration or environment variables
* Webhook URLs are never logged
* Sensitive data is excluded from notification payloads

These measures align with best practices for webhook-based integrations.

---

## 8. Integration with Existing Phases

Phase 3 integrates cleanly with earlier phases:

* Events are produced by Phase 1
* Events are persisted by Phase 2
* Notifications consume persisted or in-memory events

No refactoring of detection or persistence logic is required.

---

## 9. Out of Scope for Phase 3

The following features are intentionally excluded:

* Web dashboard integration
* User acknowledgement or reset actions
* Configuration hot reload

These features are addressed in later phases.

---

## 10. Traceability to Requirements

| Requirement ID | Description     | Phase 3 Coverage            |
| -------------- | --------------- | --------------------------- |
| FR-004         | Notifications   | Teams webhook delivery      |
| NFR-002        | Reliability     | Retry & throttling          |
| NFR-004        | Maintainability | Modular notification design |

---

## 11. Conclusion

Phase 3 introduces a reliable and extensible notification mechanism to the Watchdog Application. By integrating Microsoft Teams through a dedicated notification layer, the system ensures timely awareness of issues while preserving architectural clarity and extensibility.

This design prepares the application for Phase 4, where persisted and notified events will be visualized in a web-based dashboard.
