# Phase 4 – Web Dashboard Implementation

## 1. Introduction

This chapter describes the **implementation of Phase 4** of the Watchdog Application. In this phase, a **read-only web dashboard** was realized to visualize the operational state of the monitoring system and its detected events.

The dashboard provides insight into:

* System health
* Monitored applications
* Detected error and silence events

Phase 4 builds directly on the outputs of earlier phases:

* **Phase 1** – Core log monitoring and event detection
* **Phase 2** – Persistence and restart-safe state management
* **Phase 3** – Notification delivery and reliability mechanisms

No changes were made to the core detection logic during this phase; Phase 4 strictly focuses on **visualization and presentation**.

---

## 2. Objectives of Phase 4

The objectives defined for Phase 4 were:

* Provide a clear visual overview of system health
* Visualize monitored paths and their derived status
* Display historical error and silence events
* Ensure strict separation between backend logic and frontend rendering
* Keep the dashboard read-only to avoid unintended side effects

All objectives were achieved within the defined scope.

---

## 3. Architectural Overview

Phase 4 introduces a **presentation layer** on top of the existing architecture.

The dashboard consists of:

* A **Flask-based REST API** exposing persisted data
* A **React frontend** responsible for rendering views
* A **Bootstrap-based layout** for responsiveness and consistency

The frontend does not access the database or filesystem directly. All data is retrieved via REST endpoints, preserving architectural boundaries.

---

## 4. Backend Integration (API Layer)

The Flask backend exposes the following read-only endpoints:

| Endpoint            | Method | Description                         |
| ------------------- | ------ | ----------------------------------- |
| `/api/overview`     | GET    | Aggregated system statistics        |
| `/api/applications` | GET    | Monitored paths and derived status  |
| `/api/events`       | GET    | Historical error and silence events |

These endpoints reuse the repository layer introduced in Phase 2. No additional business logic was introduced in Phase 4.

---

## 5. Frontend Implementation

### 5.1 Technology Choices

* **React** was used for client-side rendering due to its component-based structure and industry relevance.
* **Bootstrap** was used to ensure a responsive and consistent layout.
* **React Router** was used to enable navigation between dashboard pages.

The application is executed locally within a virtual machine, which aligns with the project’s deployment constraints.

---

### 5.2 Layout and Navigation

The dashboard uses a full-page layout consisting of:

* A navigation bar at the top
* A central content area for page rendering
* A footer for contextual information

The navigation bar allows switching between:

* Dashboard overview
* Applications view
* Event history

This structure ensures clarity and minimizes cognitive load for administrators.

---

## 6. Implemented Dashboard Pages

### 6.1 Dashboard Overview

The dashboard overview serves as the **default landing page**. It provides a high-level summary of the monitoring system.

Displayed information:

* Number of monitored paths
* Number of detected error events
* Number of detected silence events
* Total number of persisted events
* Timestamp of the most recent event

All values are derived from persisted state and events.


![Dashboard Overview](./images/Dashboard.png)
> *Screenshot 4.1 – Dashboard Overview showing system statistics and event counts*

---

### 6.2 Applications View

The applications view provides a **per-path overview** of monitored log locations.

Displayed information:

* Monitored path
* Last activity timestamp
* Derived status (`OK`, `ERROR`, or `SILENT`)

Status values are calculated in the backend and visualized using color-coded badges.

![Applications](./images/Applications.png)

> *Screenshot 4.2 – Applications view showing monitored paths and their status*

---

### 6.3 Event History View

The event history view provides a **read-only audit trail** of detected incidents.

Displayed information:

* Timestamp
* Event type (Error or Silence)
* Source path
* Associated message or silence threshold

This view supports post-incident analysis and traceability.

![Dashboard Overview](./images/History.png)

> *Screenshot 4.3 – Event history view listing error and silence events*

---

## 7. Design Alignment with Analysis

The implemented dashboard follows the wireframes and design goals defined in the **Watchdog Analyse** document:

* No additional pages were introduced
* No agreed pages were removed
* The dashboard remains read-only as specified
* Visual structure matches the conceptual wireframes

This preserves traceability between analysis, implementation, and testing.

---

## 8. Limitations of Phase 4

The following limitations are known and intentional:

* No user authentication
* No acknowledgement or reset actions
* No configuration changes via the UI
* No real-time WebSocket updates

These features are explicitly deferred to a future phase.

---

## 9. Traceability to Requirements

| Requirement ID | Description       | Phase 4 Coverage     |
| -------------- | ----------------- | -------------------- |
| FR-001         | Log monitoring    | Visualized           |
| FR-003         | Silence detection | Visualized           |
| FR-004         | Notifications     | Historical view      |
| NFR-004        | Maintainability   | Layered architecture |

---

## 10. Conclusion

Phase 4 successfully introduces a web-based dashboard that visualizes the state of the Watchdog Application without impacting core monitoring logic.

By strictly separating concerns, reusing existing persistence mechanisms, and adhering to previously defined wireframes, the dashboard remains maintainable, extensible, and aligned with the project’s analysis.

This phase completes the visualization layer of the Watchdog Application and prepares the system for potential future extensions such as configuration management or time-based monitoring.
