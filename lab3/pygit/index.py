import json
from pathlib import Path


IndexEntry = tuple[str, str, str]


def write_index(entries: list[IndexEntry]) -> None:
    path = Path(".pygit/index")
    data = json.dumps(entries, indent=4)
    path.write_text(data, encoding="utf-8")


def read_index() -> list[IndexEntry]:
    path = Path(".pygit/index")
    if not path.exists():
        return []
    data = path.read_text(encoding="utf-8")
    entries: list[list[str]] = json.loads(data)
    return [(path, sha, mode) for path, sha, mode in entries]
