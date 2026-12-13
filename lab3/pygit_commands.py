import os
import sys
from collections.abc import Callable, Iterator
from pathlib import Path
from typing import TypeVar

from pygit.index import IndexEntry, read_index, write_index
from pygit.objects import Blob, Commit, Tree, hash_object, read_object


TreeEntry = tuple[str, str, str]
HistoryEntry = tuple[str, str, str]
F = TypeVar("F", bound=Callable[..., object])
commands: dict[str, Callable[..., object]] = {}


def command(name: str) -> Callable[[F], F]:
    def decorator(func: F) -> F:
        commands[name] = func
        return func
    return decorator


def require_repository() -> None:
    if not Path(".pygit/HEAD").is_file():
        raise ValueError("Not a pygit repository. Run init first.")


@command("init")
def init() -> None:
    repo = Path(".pygit")
    (repo / "objects").mkdir(parents=True, exist_ok=True)
    (repo / "refs" / "heads").mkdir(parents=True, exist_ok=True)
    head = repo / "HEAD"
    if not head.exists():
        head.write_text("ref: refs/heads/main", encoding="utf-8")


@command("add")
def add(filename: str) -> None:
    require_repository()
    path = Path(filename).resolve()
    relative = path.relative_to(Path.cwd().resolve())
    if relative.parts and relative.parts[0] == ".pygit":
        raise ValueError("Cannot add repository metadata")
    data = path.read_bytes()
    blob = Blob(data)
    sha = hash_object(blob.serialize(), "blob")
    entries = read_index()
    filename = relative.as_posix()
    mode = "100644"
    if path.stat().st_mode & 0o111:
        mode = "100755"
    entries = [entry for entry in entries if entry[0] != filename]
    entries.append((filename, sha, mode))
    write_index(entries)


def generate_tree_entries(
    entries: list[IndexEntry],
) -> Iterator[TreeEntry]:
    files: list[TreeEntry] = []
    directories: dict[str, list[IndexEntry]] = {}

    for path, sha, mode in entries:
        parts = path.split("/", 1)
        if len(parts) == 1:
            files.append((mode, path, sha))
        else:
            directory, rest = parts
            directories.setdefault(directory, []).append((rest, sha, mode))

    for directory, children in sorted(directories.items()):
        child_sha = build_tree(children)
        yield "40000", directory, child_sha

    yield from sorted(files, key=lambda entry: entry[1])


def build_tree(entries: list[IndexEntry]) -> str:
    tree_entries = list(generate_tree_entries(entries))
    tree_entries.sort(
        key=lambda entry: entry[1] + ("/" if entry[0] == "40000" else "")
    )
    tree = Tree(tree_entries)
    return hash_object(tree.serialize(), "tree")


@command("write-tree")
def write_tree() -> str:
    require_repository()
    sha = build_tree(read_index())
    print(sha)
    return sha


def current_branch() -> Path:
    require_repository()
    head = Path(".pygit/HEAD").read_text(encoding="utf-8").strip()
    if not head.startswith("ref: refs/heads/"):
        raise ValueError("Invalid HEAD")
    return Path(".pygit") / head[5:]


def current_commit(branch: Path) -> str | None:
    if not branch.exists():
        return None
    return branch.read_text(encoding="utf-8").strip() or None


@command("commit")
def commit(flag: str | list[str], message: str | None = None) -> str:
    # The direct-call form is also used by the supplied tests.
    if isinstance(flag, list):
        if len(flag) == 1:
            message = flag[0]
        elif len(flag) == 2 and flag[0] == "-m":
            message = flag[1]
        else:
            raise ValueError('Usage: commit -m "message"')
    elif flag != "-m" or message is None:
        raise ValueError('Usage: commit -m "message"')

    branch = current_branch()
    parent = current_commit(branch)
    tree_sha = build_tree(read_index())
    name = os.environ.get("GIT_AUTHOR_NAME", "PyGit User")
    email = os.environ.get("GIT_AUTHOR_EMAIL", "pygit@example.com")
    author = f"{name} <{email}>"
    obj = Commit(tree_sha, parent, author, message)
    sha = hash_object(obj.serialize(), "commit")
    branch.parent.mkdir(parents=True, exist_ok=True)
    branch.write_text(sha, encoding="utf-8")
    print(sha)
    return sha


class CommitHistoryIterator:
    def __init__(self, sha: str | None) -> None:
        self.current = sha

    def __iter__(self) -> "CommitHistoryIterator":
        return self

    def __next__(self) -> HistoryEntry:
        if self.current is None:
            raise StopIteration
        sha = self.current
        obj_type, data = read_object(sha)
        if obj_type != "commit":
            raise ValueError("Expected a commit object")
        obj = Commit.deserialize(data)
        self.current = obj.parent_hash
        return sha, obj.author, obj.message


@command("log")
def log() -> None:
    sha = current_commit(current_branch())
    for commit_sha, author, message in CommitHistoryIterator(sha):
        print(f"commit {commit_sha}")
        print(f"Author: {author}")
        print(f"\n    {message}\n")


def main() -> None:
    if len(sys.argv) < 2 or sys.argv[1] not in commands:
        print("Usage: pygit <init|add|write-tree|commit|log>", file=sys.stderr)
        raise SystemExit(1)
    handler = commands[sys.argv[1]]
    try:
        handler(*sys.argv[2:])
    except (OSError, ValueError, TypeError) as error:
        print(f"Error: {error}", file=sys.stderr)
        raise SystemExit(1) from error


if __name__ == "__main__":
    main()
