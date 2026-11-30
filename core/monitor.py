# (I/O logic)
import os
from watchdog.events import FileSystemEventHandler
from datetime import datetime
from core.parser import contains_error
from core.state import WatchdogState


class LogFileHandler(FileSystemEventHandler):
    def __init__(self, state: WatchdogState, keywords, warning_keywords=None):
        self.state = state
        self.keywords = keywords
        self.warning_keywords = warning_keywords or []

    def on_modified(self, event):
        if event.is_directory:
            return
        path = event.src_path

        if not self.state.is_path_active(path, datetime.now()):
            return

        self.process_file(path)

    def process_file(self, path: str):
        
        file_state = self.state.get_file_state(path)



        try:
            # Truncation / rotation safety
            current_size = os.path.getsize(path)
            if file_state.position > current_size:
                # File was truncated or rotated
                file_state.position = 0
            with open(path, "r", encoding="utf-8", errors="ignore") as f:
                f.seek(file_state.position)

                while True:
                    line = f.readline()
                    if not line:
                        break

                    self.state.update_activity(path)

                    for keyword in self.keywords:
                        if contains_error(line, [keyword]):
                            self.state.emit_error_event(
                                path=path,
                                line=line.strip(),
                                keyword=keyword,
                            )

                    for keyword in self.warning_keywords:
                        if contains_error(line, [keyword]):
                            self.state.emit_warning_event(
                                path=path,
                                line=line.strip(),
                                keyword=keyword,
                            )

                file_state.position = f.tell()

        except FileNotFoundError:
            pass
