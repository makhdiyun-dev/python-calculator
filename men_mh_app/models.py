from dataclasses import dataclass

@dataclass
class Entry:
    id: int = None
    timestamp: str = None
    type: str = "journal"
    mood: int = 0
    text: str = ""


@dataclass
class User:
    id: int = None
    username: str = ""
    created_at: str = None
