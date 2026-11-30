# Phase 4 – Web Dashboard Design (Flask + React)

## 1. Introduction

This document describes the **design of Phase 4** of the Watchdog Application. Phase 4 introduces a **read-only web dashboard** that visualizes the operational state of the system, monitored applications, and historical events.

Unlike earlier phases, Phase 4 introduces a **presentation layer** that consumes persisted data without interacting directly with the core detection logic.

This phase builds on:

* **Phase 1** – Core detection and event emission
* **Phase 2** – Persistence and repository layer
* **Phase 3** – Notifications and event reliability

---

## 2. Objectives of Phase 4

The objectives of Phase 4 are:

* Provide a clear visual overview of system health
* Visualize monitored applications and their states
* Display historical error and silence events
* Separate backend responsibilities from frontend rendering
* Prepare the system for future interactive actions (Phase 5)

The dashboard is **strictly read-only** in this phase.

---

## 3. Scope and Constraints

### 3.1 In Scope

* Web-based dashboard running locally in a virtual machine
* Flask-based backend exposing REST-style API endpoints
* Client-side rendering using React
* Read-only data access to persisted state

### 3.2 Out of Scope

* User authentication
* Acknowledge or reset actions
* Configuration changes via UI
* Real-time WebSocket updates
* Deployment to external hosting environments

These features are intentionally deferred to Phase 5 or beyond.

---

## 4. Technology Choices

### 4.1 Web Framework

**Chosen:** Flask

Flask is used as a lightweight backend web framework running locally inside a virtual machine. Its responsibilities are limited to:

* Serving REST API endpoints for dashboard data
* Acting as the composition root for the web layer
* Managing access to the SQLite database via repositories

Although the dashboard runs locally, a backend API is required to safely expose persisted data to the frontend. Flask was selected due to its minimalism, explicit routing model, and clear separation from the core detection logic.

---

### 4.2 Frontend Rendering Framework

**Chosen:** React

React is used for client-side rendering of the dashboard. The React application runs locally and consumes JSON data exposed by the Flask backend.

Direct access to the database or filesystem from the browser is not possible; therefore, the backend API layer remains necessary even in a local virtual machine setup.

**Rationale for choosing React over Vue:**

* Larger ecosystem and documentation
* Widely adopted in industry
* Clear component-based mental model
* Straightforward integration with REST APIs

---

### 4.3 Styling

**Chosen:** Bootstrap

Bootstrap is used to provide a responsive and consistent layout. Styling is intentionally kept simple to ensure focus remains on functionality rather than visual design.

---

## 5. High-Level Architecture

The Phase 4 architecture follows a clear separation between backend and frontend:

```
Browser (React)
      ↓
REST API (Flask)
      ↓
Repository Layer (Phase 2)
      ↓
SQLite Database
```

The frontend has **no direct access** to the database or core logic.

---

## 6. API Design

The Flask backend exposes read-only endpoints:

| Endpoint            | Method | Purpose                             |
| ------------------- | ------ | ----------------------------------- |
| `/api/overview`     | GET    | System summary statistics           |
| `/api/applications` | GET    | Monitored paths and status          |
| `/api/events`       | GET    | Historical error and silence events |

All endpoints return JSON and are idempotent.

---

## 7. Frontend Pages and Components

The frontend pages defined for Phase 4 follow the pages agreed upon in the Watchdog Analyse document. No additional pages were introduced, and no pages were removed, in order to preserve traceability between analysis and implementation.

---

### 7.1 Dashboard Overview

**Purpose:**
Provide an immediate overview of the overall system health.

**Displayed data:**

* Number of monitored paths
* Number of active error events
* Number of active silence events
* Timestamp of the most recent detected event

**Notes:**

* This page is intended as the default landing page
* All data is derived from persisted events and file state

---

### 7.2 Applications View

**Purpose:**
Provide a per-application (per monitored path) overview.

**Displayed data:**

* Monitored path
* Last activity timestamp
* Derived application status (OK / ERROR / SILENT)

**Notes:**

* Application status is derived from the most recent relevant events
* No live filesystem access is performed

---

### 7.3 Error History View

**Purpose:**
Provide traceability and auditability of all detected events.

**Displayed data:**

* Timestamp
* Event type (Error or Silence)
* Source path
* Error message or silence threshold

**Notes:**

* This page supports post-incident analysis
* All data is read-only and retrieved from persistence

---

### 7.2 Applications View

**Purpose:**
Display the state of each monitored application or log path.

**Displayed data:**

* Path name
* Last activity timestamp
* Derived status (OK / ERROR / SILENT)

---

### 7.3 Event History View

**Purpose:**
Provide traceability and auditability of detected events.

**Displayed data:**

* Timestamp
* Event type
* Source path
* Message or silence threshold

---

## 8. Wireframes

The low-level wireframes defined in the Watchdog Analyse and accompanying test plan are reused without modification.

These wireframes define:

* Page layout
* Navigation structure
* Information hierarchy

Reusing the existing wireframes ensures consistency between analysis, testing, and implementation, and avoids unnecessary redesign during later phases.

---

## 9. Data Flow

1. React frontend loads
2. Frontend requests data from Flask API
3. Flask queries repositories
4. Repositories retrieve persisted data from SQLite
5. JSON response is returned to frontend
6. React renders views based on received data

---

## 10. Traceability to Requirements

| Requirement ID | Description       | Phase 4 Coverage     |
| -------------- | ----------------- | -------------------- |
| FR-001         | Log monitoring    | Visualized           |
| FR-003         | Silence detection | Visualized           |
| FR-004         | Notifications     | Historical view      |
| NFR-004        | Maintainability   | Layered architecture |

---

## 11. Risks and Mitigations

| Risk                      | Mitigation          |
| ------------------------- | ------------------- |
| Increased complexity      | Read-only scope     |
| Frontend-backend coupling | REST boundaries     |
| Overengineering           | Limited feature set |

---

## 12. Conclusion

Phase 4 introduces a web-based dashboard using Flask and React to visualize the state of the Watchdog Application. By separating backend responsibilities from frontend rendering and reusing existing persistence mechanisms, the dashboard remains maintainable, extensible, and aligned with earlier phases.

This phase prepares the application for Phase 5, where user actions and configuration management will be introduced.
