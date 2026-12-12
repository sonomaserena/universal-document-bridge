"""Offline synthetic core measurement. Run with PYTHONPATH=src python3 tests/benchmark.py."""

import time

from support import Repo

from udb.bundle import build
from udb.common import encode
from udb.plan import Plan


def measure(count, paragraphs):
    repo = Repo()
    repo.setUp()
    try:
        for i in range(count):
            name = "guide" if i == 0 else f"topic-{i}"
            text = f"# Topic {i}\n" + "\nA **synthetic** paragraph with a `literal`.\n" * paragraphs
            repo.put(f"docs/source/{name}.md", text)
        repo.commit()
        start = time.monotonic()
        snapshot = repo.snapshot()
        raw = encode(build(Plan(snapshot)))
        print(
            count,
            "documents",
            snapshot.total,
            "input bytes",
            len(raw),
            "bundle bytes",
            round(time.monotonic() - start, 2),
            "seconds",
            flush=True,
        )
    finally:
        repo.doCleanups()


if __name__ == "__main__":
    measure(1, 2)
    measure(10, 100)
