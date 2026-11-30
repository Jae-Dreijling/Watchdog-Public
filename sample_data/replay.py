"""
Demo helper (not part of Watchdog itself).

Replays the made-up logs in this folder into ./logs, line by line, so Watchdog
sees them as live services writing to their log files:

- orders-service writes an ERROR line
- mail-service writes a WARNING line
- invoice-service writes a few lines and then goes quiet. After the silence
  threshold (5 minutes by default) Watchdog reports it as silent.

orders-service and mail-service keep writing a heartbeat line, so they stay OK.

Start Watchdog first (python app.py), then in a second terminal:
    python sample_data/replay.py
Stop with CTRL + C.
"""
import time
from datetime import datetime
from pathlib import Path

SAMPLE_DIR = Path(__file__).resolve().parent
LOG_DIR = SAMPLE_DIR.parent / "logs"

SERVICES = ["orders-service", "mail-service", "invoice-service"]
KEEP_ALIVE = ["orders-service", "mail-service"]  # invoice-service goes silent

LINE_DELAY_SECONDS = 2
HEARTBEAT_SECONDS = 30


def write_line(service: str, message: str) -> None:
    stamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with open(LOG_DIR / f"{service}.log", "a", encoding="utf-8") as f:
        f.write(f"{stamp} {message}\n")
    print(f"[{service}] {message}", flush=True)


def main() -> None:
    LOG_DIR.mkdir(exist_ok=True)

    scripts = {
        service: (SAMPLE_DIR / f"{service}.log").read_text(encoding="utf-8").splitlines()
        for service in SERVICES
    }

    # Interleave the services, like real programs writing at the same time
    longest = max(len(lines) for lines in scripts.values())
    for i in range(longest):
        for service, lines in scripts.items():
            if i < len(lines):
                write_line(service, lines[i])
                time.sleep(LINE_DELAY_SECONDS)

    print("\ninvoice-service has gone quiet. Expect a silence alert in about 5 minutes.\n", flush=True)

    while True:
        time.sleep(HEARTBEAT_SECONDS)
        for service in KEEP_ALIVE:
            write_line(service, "INFO  Heartbeat")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
