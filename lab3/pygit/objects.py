import hashlib
import zlib
from abc import ABC, abstractmethod
from pathlib import Path


class GitObject(ABC):
    @abstractmethod
    def serialize(self) -> bytes:
        pass

    @classmethod
    @abstractmethod
    def deserialize(cls, data: bytes) -> "GitObject":
        pass


class Blob(GitObject):
    def __init__(self, data: bytes) -> None:
        self.data = data

    def serialize(self) -> bytes:
        return self.data

    @classmethod
    def deserialize(cls, data: bytes) -> "Blob":
        return cls(data)


class Tree(GitObject):
    def __init__(
        self, entries: list[tuple[str, str, str]] | None = None
    ) -> None:
        self.entries = [] if entries is None else entries

    def serialize(self) -> bytes:
        result = b""
        for mode, path, sha in self.entries:
            header = f"{mode} {path}\0".encode("utf-8")
            result += header + bytes.fromhex(sha)
        return result

    @classmethod
    def deserialize(cls, data: bytes) -> "Tree":
        entries = []
        i = 0
        while i < len(data):
            end = data.index(b"\0", i)
            header = data[i:end].decode("utf-8")
            mode, path = header.split(" ", 1)
            sha = data[end + 1:end + 21].hex()
            entries.append((mode, path, sha))
            i = end + 21
        return cls(entries)


class Commit(GitObject):
    def __init__(
        self,
        tree_hash: str,
        parent_hash: str | None,
        author: str,
        message: str,
    ) -> None:
        self.tree_hash = tree_hash
        self.parent_hash = parent_hash
        self.author = author
        self.message = message

    def serialize(self) -> bytes:
        result = f"tree {self.tree_hash}\n"
        if self.parent_hash is not None:
            result += f"parent {self.parent_hash}\n"
        result += f"author {self.author}\n"
        result += f"\n{self.message}"
        return result.encode("utf-8")

    @classmethod
    def deserialize(cls, data: bytes) -> "Commit":
        text = data.decode("utf-8")
        header, message = text.split("\n\n", 1)
        fields = {}
        for line in header.splitlines():
            key, value = line.split(" ", 1)
            fields[key] = value
        return cls(
            fields["tree"], fields.get("parent"), fields["author"], message
        )


def hash_object(data: bytes, obj_type: str) -> str:
    header = f"{obj_type} {len(data)}\0".encode("utf-8")
    full_data = header + data
    sha = hashlib.sha1(full_data).hexdigest()
    compressed = zlib.compress(full_data)
    folder = Path(".pygit/objects") / sha[:2]
    folder.mkdir(parents=True, exist_ok=True)
    file = folder / sha[2:]
    file.write_bytes(compressed)
    return sha


def read_object(sha: str) -> tuple[str, bytes]:
    path = Path(".pygit/objects") / sha[:2] / sha[2:]
    compressed = path.read_bytes()
    full_data = zlib.decompress(compressed)
    header, data = full_data.split(b"\0", 1)
    obj_type, size = header.decode("utf-8").split(" ", 1)
    if len(data) != int(size):
        raise ValueError("Invalid object size")
    return obj_type, data
