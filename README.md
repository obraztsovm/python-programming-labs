
# Python Programming Labs

![Python](https://img.shields.io/badge/Python-3.12-3776AB?style=flat-square&logo=python&logoColor=white)
![Tests](https://github.com/obraztsovm/python-programming-labs/actions/workflows/test.yml/badge.svg)
![Code Style](https://img.shields.io/badge/code%20style-PEP8-blue?style=flat-square)
![Typing](https://img.shields.io/badge/typing-mypy%20strict-green?style=flat-square)

## Overview

A collection of Python programming assignments completed
at ITMO University.

The repository explores fundamental computer science concepts
through practical implementations, including cryptography,
constraint satisfaction algorithms, and version control systems.

## Laboratory Works

| # | Project | Key Concepts | Status |
|---|---------|--------------|--------|
| 01 | [Cryptography](./lab1) | Caesar cipher, Vigenère cipher, RSA | Completed |
| 02 | [Minesweeper](./lab2) | BFS, backtracking, CSP, probability | Completed |
| 03 | [PyGit](./lab3) | OOP, SHA-1, serialization, generators, iterators, decorators | Completed |

## Project Structure

```text
python-programming-labs/
├── lab1/                  # Cryptography
├── lab2/                  # Minesweeper and CSP solver
├── lab3/                  # Git implementation from scratch
│   ├── pygit/
│   │   ├── objects.py
│   │   └── index.py
│   ├── pygit_commands.py
│   └── test_lab3.py
├── .github/workflows/     # Continuous integration
├── .gitignore
├── requirements.txt
└── README.md
```

## Technologies

- Python 3.12
- Object-oriented programming
- Data structures and algorithms
- Python standard library
- Pytest
- Flake8
- Mypy
- GitHub Actions

## Getting Started

Clone the repository:

```bash
git clone https://github.com/obraztsovm/python-programming-labs.git
cd python-programming-labs
```

Install dependencies:

```bash
python -m pip install -r requirements.txt
```

## Testing and Code Quality

Run Lab 3 tests:

```bash
python -m pytest lab3/test_lab3.py -v
```

Check code style:

```bash
python -m flake8 lab3 --exclude=test_lab3.py
```

Run strict static type checking:

```bash
python -m mypy lab3 --exclude test_lab3.py --strict
```

Continuous integration is configured using GitHub Actions.

## Author

**Maxim Obraztsov**

Computer Science Student at ITMO University

[GitHub Profile](https://github.com/obraztsovm)

---

ITMO University · Python Programming · 2026
