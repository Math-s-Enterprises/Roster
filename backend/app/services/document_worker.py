"""Decode untrusted documents in short-lived, resource-limited processes."""
import base64
import json
import os
from pathlib import Path
import subprocess
import sys
import threading
from dataclasses import asdict

from app.services.document_limits import UnsupportedFile

MAX_MEMORY = 512 * 1024 * 1024
MAX_SECONDS = 20
MAX_RESULT = 8 * 1024 * 1024
_SLOTS = threading.BoundedSemaphore(2)


def _limit_memory():
    if os.name == "posix":
        import resource
        resource.setrlimit(resource.RLIMIT_AS, (MAX_MEMORY, MAX_MEMORY))
        return

    # Windows has no setrlimit. Assign this child alone to a job before
    # importing any decoders. Keep the handle alive until process exit.
    import ctypes as c
    from ctypes import wintypes as w

    class BasicLimits(c.Structure):
        _fields_ = [
            ("times", c.c_longlong * 2), ("flags", w.DWORD),
            ("working_set", c.c_size_t * 2), ("processes", w.DWORD),
            ("affinity", c.c_size_t), ("priority", w.DWORD), ("scheduling", w.DWORD),
        ]

    class ExtendedLimits(c.Structure):
        _fields_ = [
            ("basic", BasicLimits), ("io", c.c_ulonglong * 6),
            ("process_memory", c.c_size_t), ("other_memory", c.c_size_t * 3),
        ]

    kernel = c.WinDLL("kernel32", use_last_error=True)
    kernel.CreateJobObjectW.restype = w.HANDLE
    job = w.HANDLE(kernel.CreateJobObjectW(None, None))
    limits = ExtendedLimits()
    limits.basic.flags = 0x100  # JOB_OBJECT_LIMIT_PROCESS_MEMORY
    limits.process_memory = MAX_MEMORY
    if (not job or not kernel.SetInformationJobObject(job, 9, c.byref(limits), c.sizeof(limits))
            or not kernel.AssignProcessToJobObject(job, w.HANDLE(-1))):
        raise c.WinError(c.get_last_error())


def _decode(kind, data, filename, year):
    if kind == "contacts":
        from app.services.contact_import import parse
        return [asdict(row) for row in parse(data, filename)]

    from app.services.file_import import _pdf_to_images, _read_csv, _read_spreadsheet
    if kind == "pdf":
        return [base64.b64encode(page).decode("ascii") for page in _pdf_to_images(data)]
    if kind == "spreadsheet":
        weeks, pages = _read_spreadsheet(data, year)
    else:
        weeks, pages = _read_csv(data, filename, year), 1
    return {"weeks": [asdict(week) for week in weeks], "pages": pages}


def _main():
    _limit_memory()
    # Keep native parser diagnostics out of the bounded JSON response.
    output_fd = os.dup(sys.stdout.fileno())
    os.dup2(sys.stderr.fileno(), sys.stdout.fileno())
    kind, filename, year = json.loads(sys.stdin.buffer.readline())
    try:
        result = _decode(kind, sys.stdin.buffer.read(), filename, year)
        output = json.dumps(result, ensure_ascii=False).encode()
        if kind != "pdf" and len(output) > MAX_RESULT:
            raise UnsupportedFile("The import preview is too large. Split the file.")
    except UnsupportedFile as exc:
        output = json.dumps({"error": str(exc)}).encode()
    with os.fdopen(output_fd, "wb") as stream:
        stream.write(output)


def _run(kind, data, filename, year):
    header = json.dumps([kind, filename, year]).encode() + b"\n"
    try:
        child = subprocess.run(
            [sys.executable, "-B", "-m", "app.services.document_worker"],
            cwd=Path(__file__).resolve().parents[2], input=header + data,
            stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, timeout=MAX_SECONDS,
            env={**os.environ, "OPENBLAS_NUM_THREADS": "1", "OMP_NUM_THREADS": "1"},
        )
    except subprocess.TimeoutExpired:
        raise UnsupportedFile("The file took too long to read. Split it into smaller files.")
    if child.returncode:
        raise UnsupportedFile("Could not read the file. Check its format and size.")
    result = json.loads(child.stdout)
    if isinstance(result, dict) and "error" in result:
        raise UnsupportedFile(result["error"])
    if kind == "pdf":
        return [base64.b64decode(page) for page in result]
    return result


async def parse_document(kind, data, filename, year=None):
    from starlette.concurrency import run_in_threadpool
    if not _SLOTS.acquire(blocking=False):
        raise UnsupportedFile("Other imports are running. Try again shortly.")
    try:
        return await run_in_threadpool(_run, kind, data, filename, year)
    finally:
        _SLOTS.release()


if __name__ == "__main__":
    _main()
