# (business logic)
import time
from typing import Dict
from typing import List
import os
from core.events import ErrorEvent, WarningEvent, SilenceEvent, SystemEvent, SystemEventType
from datetime import datetime, time as dtime


class FileState:
    def __init__(self):
        self.position = 0
        self.last_activity = time.time()
        self.seen_since_startup = False
        self.was_active = False


class WatchdogState:
    def __init__(self, silence_threshold_seconds: int = 300): # 5 minutes
        """
        silence_threshold_seconds:
            How long a file/path may be silent before it is treated as an error
        """
        self.silence_threshold = silence_threshold_seconds

        # Per-file state
        self.files: Dict[str, FileState] = {}

        # Silence tracking
        self._silence_active: Dict[str, bool] = {}

        self.events: List[object] = []
        self.monitoring_windows: Dict[str, tuple[dtime, dtime]] = {}

    def get_file_state(self, path: str) -> FileState:
        if path not in self.files:
            self.files[path] = FileState()
            self._silence_active[path] = False
        return self.files[path]
    
    def configure_monitoring_window(
        self,
        path: str,
        start: dtime,
        end: dtime,
    ) -> None:
        self.monitoring_windows[path] = (start, end)

    def get_monitoring_window(self, path: str):
        """
        Returns the window for a path. Windows are configured per folder,
        so a file inside a configured folder uses that folder's window.
        """
        if path in self.monitoring_windows:
            return self.monitoring_windows[path]

        normalized = os.path.normpath(path)
        for base_path, window in self.monitoring_windows.items():
            base = os.path.normpath(base_path)
            if normalized == base or normalized.startswith(base + os.sep):
                return window

        return None

    def is_path_active(self, path: str, now: datetime) -> bool:
        """
        Determines whether a path is currently within its monitoring window.
        Handles INACTIVE → ACTIVE transitions.
        """

        window = self.get_monitoring_window(path)

        # Default: always active if no window configured
        if window is None:
            active = True
        else:
            start, end = window
            current_time = now.time()
            active = start <= current_time <= end

        file_state = self.get_file_state(path)

        # Detect transition from INACTIVE → ACTIVE
        if active and not file_state.was_active:
            # Reset silence logic on window entry
            self._silence_active[path] = False
            file_state.seen_since_startup = False
            file_state.last_activity = now.timestamp()

        file_state.was_active = active
        return active


    def update_activity(self, path: str) -> None:
        """
        Called whenever new log content is detected.
        Resets silence detection for this path.
        """
        file_state = self.get_file_state(path)
        file_state.last_activity = time.time()
        file_state.seen_since_startup = True
        self._silence_active[path] = False

    def emit_error_event(self, path: str, line: str, keyword: str) -> None:
        event = ErrorEvent(
            timestamp=time.time(),
            path=path,
            line=line,
            keyword=keyword,
        )
        self.events.append(event)

    def emit_warning_event(self, path: str, line: str, keyword: str) -> None:
        event = WarningEvent(
            timestamp=time.time(),
            path=path,
            line=line,
            keyword=keyword,
        )
        self.events.append(event)

    def check_for_silence(self, now: float | None = None) -> list[str]:
        """
        Returns paths that have JUST become silent.
        Each path is returned only once per silence period.
        """

        # Allow tests / callers to inject time
        if now is None:
            now = time.time()

        newly_silent = []

        for path, file_state in self.files.items():

            # Only enforce the window if one exists. Re-check it here too,
            # because a quiet file gets no file events to update was_active.
            if self.get_monitoring_window(path) is not None:
                if not self.is_path_active(path, datetime.fromtimestamp(now)):
                    continue

            if not file_state.seen_since_startup:
                continue

            if now - file_state.last_activity > self.silence_threshold:
                if not self._silence_active.get(path, False):
                    self._silence_active[path] = True

                    event = SilenceEvent(
                        timestamp=now,
                        path=path,
                        silence_threshold=self.silence_threshold,
                    )
                    self.events.append(event)
                    newly_silent.append(path)

        return newly_silent

    
        

