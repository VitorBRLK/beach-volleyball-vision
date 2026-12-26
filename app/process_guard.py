"""Execução de subprocesso cuja vida fica presa à do processo atual."""

from __future__ import annotations

import ctypes
import os
import subprocess
from collections.abc import Iterator, Sequence
from contextlib import contextmanager
from pathlib import Path
from typing import IO, Any

_KILL_ON_JOB_CLOSE = 0x2000
_EXTENDED_LIMIT_INFORMATION = 9


class _BasicLimits(ctypes.Structure):
    _fields_ = [
        ("PerProcessUserTimeLimit", ctypes.c_int64),
        ("PerJobUserTimeLimit", ctypes.c_int64),
        ("LimitFlags", ctypes.c_uint32),
        ("MinimumWorkingSetSize", ctypes.c_size_t),
        ("MaximumWorkingSetSize", ctypes.c_size_t),
        ("ActiveProcessLimit", ctypes.c_uint32),
        ("Affinity", ctypes.c_size_t),
        ("PriorityClass", ctypes.c_uint32),
        ("SchedulingClass", ctypes.c_uint32),
    ]


class _ExtendedLimits(ctypes.Structure):
    _fields_ = [
        ("BasicLimitInformation", _BasicLimits),
        ("IoInfo", ctypes.c_uint64 * 6),
        ("ProcessMemoryLimit", ctypes.c_size_t),
        ("JobMemoryLimit", ctypes.c_size_t),
        ("PeakProcessMemoryUsed", ctypes.c_size_t),
        ("PeakJobMemoryUsed", ctypes.c_size_t),
    ]


def run_guarded(command: Sequence[str], cwd: Path, stdout: IO[bytes]) -> int:
    """Executa o comando sem shell e devolve o código de saída.

    No Windows, o filho é encerrado pelo sistema se este processo cair. Se o
    vínculo não puder ser criado, o filho é encerrado e ``OSError`` é propagado.
    """

    with _kill_on_close_job() as job:
        process = subprocess.Popen(
            command,
            cwd=cwd,
            stdout=stdout,
            stderr=subprocess.STDOUT,
            shell=False,
        )
        try:
            if job is not None:
                _assign_to_job(job, process)
            return process.wait()
        except BaseException:
            process.kill()
            process.wait()
            raise


def _kernel32() -> Any:
    kernel32 = ctypes.WinDLL("kernel32", use_last_error=True)
    handle, boolean = ctypes.c_void_p, ctypes.c_int
    kernel32.CreateJobObjectW.argtypes = [ctypes.c_void_p, ctypes.c_wchar_p]
    kernel32.CreateJobObjectW.restype = handle
    kernel32.SetInformationJobObject.argtypes = [
        handle,
        ctypes.c_int,
        ctypes.c_void_p,
        ctypes.c_uint32,
    ]
    kernel32.SetInformationJobObject.restype = boolean
    kernel32.AssignProcessToJobObject.argtypes = [handle, handle]
    kernel32.AssignProcessToJobObject.restype = boolean
    kernel32.CloseHandle.argtypes = [handle]
    kernel32.CloseHandle.restype = boolean
    return kernel32


@contextmanager
def _kill_on_close_job() -> Iterator[int | None]:
    """Cria o Job Object; fora do Windows não há vínculo e o valor é ``None``."""

    if os.name != "nt":
        yield None
        return
    kernel32 = _kernel32()
    # O handle não é herdável: só este processo mantém o job aberto.
    job = kernel32.CreateJobObjectW(None, None)
    if not job:
        raise ctypes.WinError(ctypes.get_last_error())
    try:
        limits = _ExtendedLimits()
        limits.BasicLimitInformation.LimitFlags = _KILL_ON_JOB_CLOSE
        if not kernel32.SetInformationJobObject(
            job,
            _EXTENDED_LIMIT_INFORMATION,
            ctypes.byref(limits),
            ctypes.sizeof(limits),
        ):
            raise ctypes.WinError(ctypes.get_last_error())
        yield job
    finally:
        kernel32.CloseHandle(job)


def _assign_to_job(job: int, process: subprocess.Popen[bytes]) -> None:
    handle = int(process._handle)  # type: ignore[attr-defined]
    if not _kernel32().AssignProcessToJobObject(job, handle):
        raise ctypes.WinError(ctypes.get_last_error())
