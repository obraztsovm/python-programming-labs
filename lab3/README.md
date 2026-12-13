
# Lab 03 — PyGit

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![Tests](https://img.shields.io/badge/tests-31%20passed-brightgreen?style=flat-square)
![Flake8](https://img.shields.io/badge/flake8-passed-brightgreen?style=flat-square)
![Mypy](https://img.shields.io/badge/mypy-strict-brightgreen?style=flat-square)

A lightweight Git implementation written from scratch in Python.

## Цель работы

Изучить внутреннее устройство системы контроля версий Git
путём реализации её основных механизмов на языке Python.

## Условие задания

### Часть I. Ядро репозитория и объектная модель

- Реализовать команду `init`.
- Создать абстрактный класс `GitObject`.
- Реализовать классы `Blob`, `Tree` и `Commit`.
- Реализовать сериализацию и десериализацию объектов.
- Вычислять SHA-1 хеши объектов.
- Организовать контентно-адресуемое хранилище.

### Часть II. Индекс и создание коммитов

- Реализовать чтение и запись индекса.
- Реализовать команду `add`.
- Построить рекурсивный генератор для создания деревьев.
- Реализовать команду `write-tree`.
- Реализовать создание коммитов и обновление указателей веток.

### Часть III. История и навигация

- Реализовать класс `CommitHistoryIterator`.
- Реализовать команду `log`.
- Создать декоратор `@command`.
- Организовать регистрацию и вызов команд через словарь.

## Supported Commands

| Command | Description |
|---------|-------------|
| `init` | Initialize a repository |
| `add <filename>` | Add or update a file in the index |
| `write-tree` | Build and store the directory tree |
| `commit -m <message>` | Create a commit |
| `log` | Display commit history |

## Architecture

```text
lab3/
├── pygit/
│   ├── __init__.py
│   ├── objects.py
│   └── index.py
├── pygit_commands.py
├── test_lab3.py
└── README.md
```

| Module | Responsibility |
|--------|----------------|
| `objects.py` | Object model, serialization, hashing and storage |
| `index.py` | Reading and writing the staging area |
| `pygit_commands.py` | CLI, commands, generator and history iterator |
| `test_lab3.py` | Automated tests |

## Object Model

```mermaid
classDiagram
    GitObject <|-- Blob
    GitObject <|-- Tree
    GitObject <|-- Commit

    class GitObject {
        <<abstract>>
        serialize()
        deserialize()
    }

    class Blob {
        bytes data
    }

    class Tree {
        list entries
    }

    class Commit {
        str tree_hash
        str parent_hash
        str author
        str message
    }
```

## Repository Structure

After initialization, PyGit creates the following structure:

```text
.pygit/
├── objects/
├── refs/
│   └── heads/
└── HEAD
```

The index is created when a file is staged.
The branch reference is created after the first commit.

Objects are identified by their SHA-1 hashes and stored
using zlib compression.

## Commit Workflow

```mermaid
flowchart TD
    A[Working Directory] --> B[add]
    B --> C[Blob Storage]
    B --> D[Index]
    D --> E[Recursive Tree Generator]
    E --> F[Root Tree]
    F --> G[Commit Object]
    G --> H[Branch Reference]
    H --> I[Commit History]
```

## Usage

Run the following commands from the repository root.
A separate directory is used for demonstration.

```powershell
mkdir pygit_demo
cd pygit_demo
```

Initialize a repository:

```powershell
py -3.12 ../lab3/pygit_commands.py init
```

Create and stage a file:

```powershell
Set-Content README.md "Hello, PyGit!"
py -3.12 ../lab3/pygit_commands.py add README.md
```

Build the directory tree:

```powershell
py -3.12 ../lab3/pygit_commands.py write-tree
```

Create a commit:

```powershell
py -3.12 ../lab3/pygit_commands.py commit -m "Initial commit"
```

Display commit history:

```powershell
py -3.12 ../lab3/pygit_commands.py log
```

## Key Concepts

- Object-oriented programming
- Abstract base classes
- Serialization and deserialization
- Content-addressable storage
- SHA-1 hashing
- Lossless compression with zlib
- Recursive generators
- Iterator protocol
- Decorators
- Static type checking

## Testing

Run from the root of the project:

```bash
python -m pytest lab3/test_lab3.py -v
python -m flake8 lab3 --exclude=test_lab3.py
python -m mypy lab3 --exclude test_lab3.py --strict
```

### Results

| Check | Result |
|-------|--------|
| Pytest | 31/31 passed |
| Flake8 | No violations |
| Mypy strict | No issues |
| GitHub Actions | Passed |

## Limitations

PyGit is an educational implementation of selected Git
mechanisms, not a complete replacement for Git.

---

[Back to repository overview](../README.md)
