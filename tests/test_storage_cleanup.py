"""Limpeza dos restos de uma execução interrompida."""

from __future__ import annotations

from pathlib import Path
from unittest.mock import patch
from uuid import uuid4

from app.runner import (
    ConcurrentExecutionError,
    ExecutionStatus,
    PipelineRequest,
    PipelineRunner,
)
from app.storage import remove_interrupted_leftovers


def _touch(path: Path) -> Path:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(b"x")
    return path


def test_removes_only_leftovers(tmp_path: Path) -> None:
    work, outputs = tmp_path / "work", tmp_path / "outputs"
    stale = [
        _touch(outputs / ".resultado_a.abc.partial.mp4"),
        _touch(work / "antiga" / f"{uuid4().hex}.mp4"),
        _touch(work / "antiga" / f"{uuid4().hex}.pt"),
    ]
    current = _touch(work / "atual" / f"{uuid4().hex}.mp4")
    kept = [
        current,
        _touch(outputs / "resultado_a.mp4"),
        _touch(work / "antiga" / "anotacoes.txt"),
        _touch(work / "antiga" / "nome-do-usuario.mp4"),
    ]

    remove_interrupted_leftovers(work, outputs, keep=(current,))

    assert not any(path.exists() for path in stale)
    assert all(path.exists() for path in kept)


def test_missing_directories_are_ignored(tmp_path: Path) -> None:
    remove_interrupted_leftovers(tmp_path / "work", tmp_path / "outputs", keep=())


def test_locked_file_does_not_stop_cleanup(tmp_path: Path) -> None:
    outputs = tmp_path / "outputs"
    _touch(outputs / ".a.abc.partial.mp4")

    with patch.object(Path, "unlink", side_effect=PermissionError("em uso")):
        remove_interrupted_leftovers(tmp_path / "work", outputs, keep=())


def _request(root: Path) -> PipelineRequest:
    _touch(root / "run.py")
    session = root / "data" / "work" / "atual"
    return PipelineRequest(
        _touch(session / f"{uuid4().hex}.mp4"),
        root / "data" / "outputs" / "resultado.mp4",
        _touch(session / f"{uuid4().hex}.pt"),
    )


def test_runner_cleans_before_starting_and_keeps_current_files(tmp_path: Path) -> None:
    request = _request(tmp_path)
    partial = _touch(tmp_path / "data" / "outputs" / ".antigo.abc.partial.mp4")
    upload = _touch(tmp_path / "data" / "work" / "antiga" / f"{uuid4().hex}.mp4")

    def run(*_args: object) -> int:
        assert not partial.exists() and not upload.exists()
        assert request.input_path.exists() and request.model_path.exists()
        _touch(request.output_path)
        return 0

    with (
        patch("app.runner.probe_video"),
        patch("app.runner.run_guarded", side_effect=run),
    ):
        result = PipelineRunner(tmp_path).execute(request)

    assert result.status == ExecutionStatus.COMPLETED


def test_blocked_execution_does_not_clean(tmp_path: Path) -> None:
    request = _request(tmp_path)
    partial = _touch(tmp_path / "data" / "outputs" / ".ativo.abc.partial.mp4")

    with (
        patch("app.runner.probe_video"),
        patch(
            "app.runner.ExecutionLock.__enter__",
            side_effect=ConcurrentExecutionError("Já existe um processamento."),
        ),
    ):
        PipelineRunner(tmp_path).execute(request)

    assert partial.exists()
