# Phase 5 – Time-Based Monitoring & Operational Control (Revised Design)

## 1. Introduction

This document describes the **revised design of Phase 5** of the Watchdog Application. Phase 5 extends the system with **time-based monitoring constraints** and limited operational control, enabling more context-aware alerting without compromising detection accuracy.

This revision replaces earlier Phase 5 drafts and reflects updated operational requirements identified during real-world testing.

Phase 5 builds on:

* **Phase 1** – Core log monitoring and event detection
* **Phase 2** – Persistence and restart-safe state handling
* **Phase 3** – Notification delivery
* **Phase 4** – Read-only dashboard visualization

---

## 2. Core Design Goals

Phase 5 introduces time-based monitoring with the following goals:

* Reduce alert noise outside operational hours
* Preserve correctness of error detection
* Avoid false silence alerts at window boundaries
* Ensure deterministic, restart-safe behavior
* Keep core parsing logic unchanged

---

## 3. Monitoring Window Model

### 3.1 Single Active Window per Path

Each monitored path has **at most one active monitoring window** per day.

Example:

```text
Path: ./logs/orders-service
Active Window: 08:00 – 20:00
```

If no window is defined, the path is treated as **always active**.

---

### 3.2 Monitoring States

Each monitored path can be in one of two states:

* **ACTIVE** – monitoring enabled
* **INACTIVE** – monitoring suppressed

State transitions are determined purely by **current time vs configured window**.

---

## 4. Event Handling Rules (Critical Section)

### 4.1 File Position Handling (Explicit Change)

When a path is **outside its active window**:

* ❌ File positions are **NOT updated**
* ❌ Log content is **NOT consumed**
* ❌ No ErrorEvent is emitted
* ❌ No SilenceEvent is emitted

The file is effectively **ignored** during inactive periods.

This ensures:

* Errors occurring outside the window are not lost
* Log offsets remain aligned with monitoring intent

---

### 4.2 Error Events at Window Re-entry

When a path transitions from **INACTIVE → ACTIVE**:

* File reading resumes from the **last known position**
* Any error lines written during the inactive period **are detected**
* Error events are emitted **normally**
* Notifications are sent as usual

This guarantees that **important failures are not missed**, even if they occurred outside monitoring hours.

---

### 4.3 Silence Detection Behavior

Silence detection follows special rules:

* Silence detection is **disabled** while a path is INACTIVE
* Silence timers do **not accumulate** during inactive periods
* On transition to ACTIVE:

  * Silence timers are reset
  * Silence detection starts fresh
  * ❌ No immediate SilenceEvent is emitted

This prevents false-positive silence alerts at the start of an active window.

---

## 5. Time Evaluation Strategy

### 5.1 Evaluation Timing

Time-based evaluation occurs:

* Before reading log files
* Before emitting any domain events

Conceptual flow:

```text
File system event
→ Check monitoring window
→ If ACTIVE:
     Read file
     Emit ErrorEvent if applicable
     Update silence state
→ If INACTIVE:
     Ignore event
```

This keeps the parser and persistence logic unchanged.

---

## 6. Persistence Design

### 6.1 Monitored Path Configuration

Each monitored path stores:

```sql
monitored_paths (
    path TEXT PRIMARY KEY,
    enabled INTEGER NOT NULL,
    window_start TEXT,  -- HH:MM
    window_end TEXT     -- HH:MM
)
```

If `window_start` and `window_end` are `NULL`, the path is always active.

---

### 6.2 State Persistence Guarantees

* File position is only persisted during ACTIVE monitoring
* Silence state is reset on ACTIVE window entry
* Historical events remain unchanged

---

## 7. Integration with Existing Phases

### 7.1 Core Monitoring

* Parser remains unchanged
* Monitor logic gains a window gate
* State management remains authoritative

### 7.2 Notifications

* Notifications are sent only for emitted events
* No special handling required for inactive periods

### 7.3 Dashboard (Phase 4)

The dashboard may optionally display:

* Monitoring window per path
* Current ACTIVE / INACTIVE state

No UI-based editing is required initially.

---

## 8. Operational Control (Deferred but Compatible)

Phase 5 remains compatible with future features such as:

* Manual enable / disable per path
* Acknowledge events
* Reset detection state

These features are **not required** to implement time-based monitoring.

---

## 9. Edge Cases and Guarantees

| Scenario                       | Expected Behavior              |
| ------------------------------ | ------------------------------ |
| Error occurs outside window    | Detected on next ACTIVE window |
| Silence during inactive window | Ignored                        |
| Startup during inactive window | No events                      |
| Restart during inactive window | File position preserved        |
| Window opens                   | Errors detected, silence reset |

---

## 10. Risks and Mitigations

| Risk                      | Mitigation                             |
| ------------------------- | -------------------------------------- |
| Large backlog on re-entry | Controlled by log size and persistence |
| Operator confusion        | Dashboard indicators                   |
| Missed alerts             | File positions preserved               |
| Time drift                | Server time as source of truth         |

---

## 11. Backward Compatibility

* Existing monitored paths remain valid
* Default behavior is “always active”
* No migration required for existing events

---

## 12. Conclusion

This revised Phase 5 design introduces **time-based monitoring** in a deterministic, operator-friendly manner. By enforcing a single monitoring window per path, suspending file consumption during inactive periods, and carefully handling window transitions, the Watchdog Application gains contextual awareness without sacrificing correctness or reliability.

This phase completes the transition from continuous monitoring to **intentional monitoring**, aligning the system with real operational workflows.

---

## 📌 Notes for Implementation

* Time checks must occur before file access
* Window transitions should be explicitly detected
* Silence state must be reset on activation
* Error detection must resume from last persisted position

