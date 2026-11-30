from dataclasses import dataclass
from enum import Enum
from typing import Optional

class SystemEventType(str, Enum):
    STARTUP = "STARTUP"
    SHUTDOWN = "SHUTDOWN"
    CRASH = "CRASH"
    RECOVERY = "RECOVERY"

@dataclass(frozen=True)
class ErrorEvent:
    timestamp: float
    path: str
    line: str
    keyword: str


@dataclass(frozen=True)
class WarningEvent:
    timestamp: float
    path: str
    line: str
    keyword: str


@dataclass(frozen=True)
class SilenceEvent:
    timestamp: float
    path: str
    silence_threshold: int

@dataclass(frozen=True)
class SystemEvent:
    timestamp: float
    event_type: SystemEventType
    message: str
    path: Optional[str] = None



# FR-004 (notifications)
# FR-007 (reset later)