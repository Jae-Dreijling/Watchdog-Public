# Watchdog Project – Handover & Activation Guide

## 1. Purpose of This Document

This document explains how to **run**, **understand**, and **extend** the Watchdog project.

It is intended for:

* Future maintainers of the project
* Developers onboarding onto the codebase

The Watchdog system monitors log files, detects errors and silence, sends notifications, and visualizes system health through a web dashboard.

---

## 2. High-Level Overview

The Watchdog consists of **four main parts**:

1. **Core Watchdog Process**

   * Monitors log files
   * Detects error keywords
   * Detects silence during active monitoring windows
   * Emits domain events

2. **Persistence Layer (SQLite)**

   * Stores events (error, silence, system)
   * Stores file state (position, last activity)
   * Tracks whether events are still “active”

3. **Notification Layer**

   * Sends alerts to Microsoft Teams (via webhook)
   * Console fallback for local/dev environments
   * Throttling to prevent alert spam

4. **Web Dashboard**

   * Flask REST API (read-only + reset endpoints)
   * React frontend (Bootstrap styling)
   * Displays system state, errors, silence, and monitoring windows

---

## 3. How to Run the Watchdog (Core Process)

### 3.1 Prerequisites

* Python 3.11+ (tested on Windows)
* Node.js + npm (for frontend)
* Access to monitored log paths
* (Optional) Microsoft Teams webhook URL

---

### 3.2 Python Environment Setup

From the project root:

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

> ⚠️ If PowerShell blocks activation, temporarily allow scripts:

```powershell
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
```

---

### 3.3 Configuration (`config/config.yaml`)

Example:

```yaml
monitored_paths:
  - path: "./logs/orders-service"
    active_window:
      start: "08:00"
      end: "20:00"

error_keywords:
  - ERROR
  - CRITICAL
  - EXCEPTION
```

The Teams webhook URL is read from the `TEAMS_WEBHOOK_URL` environment variable (see `.env.example`), not from this file.

Key concepts:

* **Each path can have exactly one active monitoring window**
* Outside the window:

  * Silence detection is disabled
  * File position is not advanced
* Errors written outside the window are detected once the window re-opens

---

### 3.4 Start the Watchdog

```bash
python app.py
```

You should see:

* `[STARTUP] Watchdog service started`
* “Monitoring: …” messages
* Errors and silence printed + sent to Teams

Stop with:

```text
CTRL + C
```

This emits a **SHUTDOWN** system event (notification only, not persisted).

---

## 4. Event Model (Important!)

### 4.1 Event Types

| Event        | Purpose                          |
| ------------ | -------------------------------- |
| ErrorEvent   | Error keyword detected           |
| SilenceEvent | No activity during active window |
| SystemEvent  | Startup / Shutdown / Crash       |

### 4.2 Active vs Inactive Events

* Events are stored with `active = 1`
* When a new error/silence occurs:

  * Previous active events for that path are deactivated
* Resetting a path:

  * Marks all matching events as `active = 0`
* **Dashboard status is derived ONLY from active events**

This avoids ambiguity and makes the database the single source of truth.

---

## 5. Web Dashboard – How to Run

### 5.1 Backend (Flask API)

From project root:

```bash
python -m web.api
```

Runs on:

```
http://127.0.0.1:5000
```

Available endpoints:

* `GET /api/overview`
* `GET /api/applications`
* `GET /api/events`
* `POST /api/events/reset`

---

### 5.2 Frontend (React)

```bash
cd frontend
npm install
npm run dev
```

Runs on:

```
http://localhost:5173
```

The frontend polls the backend every 30 seconds and also supports manual refresh.

---

## 6. Dashboard Behavior (What You See)

### Applications View

For each monitored path:

* Path
* Last activity timestamp
* Status:

  * `ERROR`
  * `SILENT`
  * `OK`
  * `INACTIVE` (outside window)
* Monitoring window (e.g. `08:00–20:00`)
* Reset button (clears active events)

### Status Logic (Backend)

Status is determined by:

1. Is monitoring active right now?
2. Are there any active ErrorEvents?
3. Are there any active SilenceEvents?

No guessing, no duplication.

---

## 7. Reset Functionality (Important)

Reset is implemented **by path prefix**, not exact file:

```sql
UPDATE events
SET active = 0
WHERE path LIKE '<path>%'
```

This means:

* Resetting a folder clears all related files
* Matches user expectations (“reset this log/folder”)

---

## 8. Silence Detection Rules (Carefully Designed)

Silence is detected only when:

* Path is within its active window
* The file has had activity since the window opened
* Silence threshold is exceeded
* Silence has not already been triggered

This avoids:

* False alerts at startup
* Alerts immediately when a window opens
* Duplicate silence notifications

---

## 9. What Is Intentionally NOT Implemented (Yet)

* Authentication / authorization
* Multiple monitoring windows per path
* Per-path silence thresholds
* Real-time WebSocket updates
* Persistent UI preferences

These were deliberately postponed to keep the system stable and understandable.

---

## 10. Recommended Next Improvements (High Value)

If this project is extended later, the **best next additions** are:

### 🔹 1. UI Enhancements

* Disable reset button if no active events
* Show “last reset at” timestamp
* Confirmation modal before reset

### 🔹 2. Event History Improvements

* Filter by path
* Filter by event type
* Mark events as acknowledged (separate from active)

### 🔹 3. Monitoring Improvements

* Per-path silence thresholds
* Holiday / weekend exclusion windows
* Read-only “maintenance mode” toggle

### 🔹 4. Operational Improvements

* Supervisor / service wrapper
* Health-check endpoint
* Log rotation awareness dashboard

---

## 11. Final Notes

* The system is **event-driven**
* The database is the **single source of truth**
* Monitoring logic is isolated from presentation
* Time-based monitoring is implemented cleanly and test-covered
* The project is safe to extend without refactoring core logic
