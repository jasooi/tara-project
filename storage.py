"""Small, atomic file operations and one writer per run directory."""
import csv
import hashlib
import json
import os
import tempfile
from contextlib import contextmanager
from pathlib import Path


def dumps(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, allow_nan=False)


def digest(text):
    return hashlib.sha256(text.encode("utf-8")).hexdigest()


@contextmanager
def atomic_file(path, *, binary=False):
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    options = {} if binary else {"encoding": "utf-8", "newline": ""}
    with tempfile.NamedTemporaryFile(mode="wb" if binary else "w", dir=path.parent,
                                     delete=False, **options) as stream:
        tmp = Path(stream.name)
        try:
            yield stream
            stream.flush()
            os.fsync(stream.fileno())
            stream.close()
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)


def write_text(path, text):
    with atomic_file(path) as stream:
        stream.write(text)


def write_json(path, value):
    write_text(path, dumps(value) + "\n")


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def write_csv(path, columns, rows):
    with atomic_file(path) as stream:
        writer = csv.DictWriter(stream, columns)
        writer.writeheader()
        writer.writerows(rows)


@contextmanager
def run_lock(directory):
    import fcntl
    directory.mkdir(parents=True, exist_ok=True)
    with (directory / ".pipeline.lock").open("a+") as handle:
        try:
            fcntl.flock(handle, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError:
            raise ValueError(f"Another process is writing to {directory}") from None
        yield
