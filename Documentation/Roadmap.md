# Watchdog Application – Phase Planning & Roadmap

## 1. Purpose of this Document

This document provides a **high-level planning overview** for the Watchdog Application. Its purpose is to:

* Explain how the project phases build on each other
* Justify the ordering and scope of each phase
* Show realistic time planning aligned with project deadlines
* Demonstrate controlled scope management and planning skills at HBO level

This document complements the Phase 1 Implementation Report and the Phase 2 Design Document.

---

## 2. Phase Overview

The Watchdog Application is developed using a phased approach. Each phase introduces a distinct set of responsibilities while preserving architectural stability.

| Phase   | Name                         | Focus                                          |
| ------- | ---------------------------- | ---------------------------------------------- |
| Phase 1 | Core Detection               | Monitoring, parsing, silence detection, events |
| Phase 2 | Persistence & Event Handling | SQLite, repositories, durability               |
| Phase 3 | Notifications                | Microsoft Teams, retry, throttling             |
| Phase 4 | Web Dashboard (Read-only)    | Visibility and monitoring UI                   |
| Phase 5 | Actions & Configuration      | Reset, acknowledge, hot reload                 |

---

## 3. Rationale for Phase Ordering

### 3.1 Why Core Detection Comes First

Phase 1 establishes a reliable, deterministic core. Without this foundation, persistence, notifications, and UI would amplify instability rather than add value.

---

### 3.2 Why Persistence Precedes Notifications and UI

Persistence is treated as infrastructure rather than functionality. By introducing SQLite before notifications or a UI:

* Restart safety is guaranteed
* Historical data becomes available
* Future features do not require refactoring core logic

---

### 3.3 Why Notifications Come Before the UI

Notifications are a direct consumer of domain events. Implementing them before the UI ensures:

* Correct event semantics
* Reliable delivery guarantees
* Reduced complexity when adding UI components later

---

### 3.4 Why Actions Are Last

Administrative actions require coordination between:

* Persistent state
* User intent
* Detection logic

Deferring these actions prevents premature complexity.

---

## 4. Time-Based Planning (December–January)

### 4.1 Current Status (19-12-2025)

Completed:

* Phase 1 – Core Detection (implemented and documented)
* Phase 2 – Persistence & Event Handling (designed)

---

### 4.2 Planned Holiday Break

* **20-12-2025 → 05-01-2026**: No active development

This break is accounted for explicitly in the planning.

---

### 4.3 Planned Milestones After Holiday

#### Target: 09-01-2026 – Reach Phase 4

| Date       | Goal                                      |
| ---------- | ----------------------------------------- |
| 05-01-2026 | Resume work, review Phase 2 design        |
| 06-01-2026 | Implement Phase 2 (SQLite + repositories) |
| 07-01-2026 | Complete Phase 2 testing & validation     |
| 08-01-2026 | Implement Phase 3 (Notifications)         |
| 09-01-2026 | Phase 4 (Read-only UI) functional         |

---

### 4.4 Finalization Period

**09-01-2026 → 16-01-2026**

Planned activities:

* Complete Phase 4 UI
* Implement Phase 5 actions (reset, acknowledge, config reload)
* Documentation updates
* Final testing and validation

---

## 5. Risk Management

Identified risks and mitigations:

| Risk                   | Mitigation                    |
| ---------------------- | ----------------------------- |
| Scope creep            | Strict phase boundaries       |
| Time pressure          | UI kept intentionally minimal |
| Overengineering        | Event-driven core reused      |
| Integration complexity | Repository pattern            |

---

## 6. Traceability Across Phases (Preview)

| Requirement | Phase(s) Addressing It |
| ----------- | ---------------------- |
| FR-001      | Phase 1, Phase 2       |
| FR-002      | Phase 1                |
| FR-003      | Phase 1, Phase 2       |
| FR-004      | Phase 3                |
| FR-005      | Phase 5                |
| FR-006      | Phase 5                |
| FR-007      | Phase 5                |

---

## 7. Conclusion

This phased roadmap demonstrates a controlled, realistic, and technically justified approach to developing the Watchdog Application. By aligning architectural decisions with time constraints and assessment goals, the project remains both feasible and professionally structured.

The phased plan ensures that critical functionality is delivered early, while advanced features are implemented incrementally without destabilizing the core system.
