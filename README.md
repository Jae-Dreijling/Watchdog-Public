# Watchdog

Watchdog keeps an eye on the log files of several programs at once. When one of them writes an error or a warning, or suddenly stops writing anything, it tells the developers in Microsoft Teams.

> **About this repository**
> This is a public version of a tool I built as the only developer during my internship. The original is kept private, because the company still uses it in practice and builds on it. Company-specific names, settings and data have been replaced with placeholders.

## Why it exists

The services I worked with ran in the background and wrote everything to log files. When something went wrong, nobody saw it. A service could hit an error, or just quietly stop running, and the first sign was usually someone complaining that their order, mail or report never arrived.

Watchdog turns that around: it reads the logs as they are written and raises an alert the moment something looks off, so developers hear about it before anyone else does.

It looks for three things:

- **Errors**: a line containing a keyword like `ERROR`, `CRITICAL` or `EXCEPTION`.
- **Warnings**: a line containing a warning keyword like `WARNING`. These are reported separately, so a warning never looks like an error.
- **Silence**: a log that was active but has written nothing for a while (5 minutes by default). Usually that means the program has hung or died.

## How it works

Watchdog is split into layers that each do one job:

```
  log files (one folder or many)
        │  file system events
        ▼
┌───────────────────┐
│ Detection         │  core/monitor.py, core/parser.py
│ reads new lines,  │  matches keywords, notices silence
│ finds keywords    │
└────────┬──────────┘
         │  ErrorEvent / WarningEvent / SilenceEvent / SystemEvent
         ▼
┌───────────────────┐
│ State             │  core/state.py, persistence/
│ file positions,   │  SQLite: events + file positions,
│ active windows,   │  so a restart picks up where it left off
│ event history     │
└────────┬──────────┘
         │
    ┌────┴─────────────────────┐
    ▼                          ▼
┌───────────────────┐  ┌───────────────────┐
│ Alerting          │  │ Dashboard         │
│ Teams webhook     │  │ Flask API (web/)  │
│ (or console),     │  │ + React frontend  │
│ retry + throttle  │  │ (frontend/)       │
└───────────────────┘  └───────────────────┘
```

- **Detection** watches the configured folders. When a file changes, it reads only the new lines (it remembers how far it got) and checks them against the keywords.
- **State** keeps track of each file: its last read position, when it was last active and whether it is inside its monitoring window (for example 08:00–20:00, so quiet nights don't count as silence). Events and file positions are stored in SQLite.
- **Alerting** sends each event to a Teams webhook, with retries and a throttle so a burst of errors doesn't flood the channel. Without a webhook, alerts are printed to the console.
- **Dashboard** shows which logs are OK, in error, silent, warning or outside their window, lists the event history, and lets you reset a log once the problem is handled.

## Running it with the sample data

You need Python 3.11+ (and Node.js if you want the dashboard).

```bash
python -m venv .venv
.venv\Scripts\activate          # Windows
# source .venv/bin/activate     # macOS / Linux
pip install -r requirements.txt
```

**1. Start Watchdog.** It watches the `./logs` folder (see `config/config.yaml`).

```bash
python app.py
```

**2. In a second terminal, start the fake services.** `sample_data/replay.py` writes the made-up logs in `sample_data/` into `./logs`, line by line, the way three running services would:

```bash
python sample_data/replay.py
```

What you should see in the Watchdog terminal:

| Service           | What it does                                  | What Watchdog reports                   |
| ----------------- | --------------------------------------------- | --------------------------------------- |
| `orders-service`  | writes `ERROR Order 10232 failed: ...`        | `[ERROR DETECTED]` within seconds       |
| `mail-service`    | writes `WARNING SMTP server slow to respond`  | `[WARNING DETECTED]` within seconds     |
| `invoice-service` | writes a few lines, then stops                | `[SILENCE DETECTED]` after ~5 minutes   |

Stop both with `CTRL + C`.

### Sending alerts to Teams (optional)

Watchdog reads the webhook URL from the `TEAMS_WEBHOOK_URL` environment variable. It is never stored in the config. The easiest way is a `.env` file, which Watchdog loads on startup and git ignores:

```bash
cp .env.example .env
# then fill in TEAMS_WEBHOOK_URL=https://your-teams-workflow-webhook-url
```

A variable set in your shell works too. If it isn't set, alerts go to the console.

### Dashboard (optional)

With Watchdog running, start the API and the frontend in two more terminals:

```bash
python -m web.api          # http://127.0.0.1:5000
```

```bash
cd frontend
npm install
npm run dev                # http://localhost:5173
```

API endpoints: `GET /api/overview`, `GET /api/applications`, `GET /api/events`, `POST /api/events/reset`.

## Configuration

`config/config.yaml`:

```yaml
monitored_paths:
  - path: "./logs"
    active_window:        # only monitor between these times
      start: "00:00"
      end: "23:59"

error_keywords:
  - ERROR
  - CRITICAL
  - EXCEPTION

warning_keywords:
  - WARNING
```

Keywords are matched case-insensitively anywhere in a line. A window set on a folder applies to every log file inside it. Outside the window, silence is ignored and the file isn't read. Anything written in the meantime is picked up once the window opens again.

## Running the tests

```bash
pytest
```

The tests cover keyword parsing, error, warning and silence detection, monitoring windows, notification throttling and the SQLite persistence.

## Project structure

```
├── app.py                # starts the watcher loop
├── config/config.yaml    # paths, windows, keywords
├── core/                 # detection + state (events, parser, monitor, state)
├── persistence/          # SQLite database + repositories
├── notifications/        # Teams client, console client, throttling notifier
├── web/                  # Flask API for the dashboard
├── frontend/             # React + Bootstrap dashboard
├── sample_data/          # made-up logs + replay script for the demo
├── tests/                # unit + integration tests
└── Documentation/        # design documents and phase reports from the internship
```

## A note on the documentation

The documents in `Documentation/` started as my own notes from the internship. I used AI to help format and clean them up into proper documents.

## Author

Built by Jae Dreijling: [cv.kaeljourney.com](https://cv.kaeljourney.com)
