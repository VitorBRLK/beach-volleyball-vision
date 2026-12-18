from __future__ import annotations

from io import BytesIO
from pathlib import Path
from unittest.mock import MagicMock, patch

import cv2
import numpy as np
import pytest

from app.storage import remove_temporary_file, save_uploaded_file
from app.validation import (
    ValidationError,
    probe_video,
    read_video_codec,
    validate_model,
)


def _write_mp4v_video(path: Path) -> Path:
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), 5.0, (32, 32))
    assert writer.isOpened()
    for _ in range(2):
        writer.write(np.zeros((32, 32, 3), dtype=np.uint8))
    writer.release()
    return path


def test_read_video_codec_returns_lowercase_fourcc(tmp_path: Path) -> None:
    video = _write_mp4v_video(tmp_path / "saida.mp4")

    assert read_video_codec(video) == "fmp4"


def test_read_video_codec_returns_none_when_video_does_not_open(
    tmp_path: Path,
) -> None:
    invalid = tmp_path / "corrompido.mp4"
    invalid.write_bytes(b"nao e video")

    assert read_video_codec(invalid) is None


def test_read_video_codec_returns_none_for_zero_fourcc(tmp_path: Path) -> None:
    capture = MagicMock()
    capture.isOpened.return_value = True
    capture.get.return_value = 0.0

    with patch("cv2.VideoCapture", return_value=capture):
        assert read_video_codec(tmp_path / "saida.mp4") is None
    capture.release.assert_called_once()


def test_rejects_missing_model(tmp_path: Path) -> None:
    with pytest.raises(ValidationError, match="não foi encontrado"):
        validate_model(tmp_path / "ausente.pt")


def test_rejects_invalid_video_extension_before_opening(tmp_path: Path) -> None:
    invalid = tmp_path / "conteudo.txt"
    invalid.write_bytes(b"nao e video")

    with pytest.raises(ValidationError, match="Formato de vídeo"):
        probe_video(invalid)


def test_upload_uses_generated_name_and_ignores_traversal(tmp_path: Path) -> None:
    destination = save_uploaded_file(
        BytesIO(b"video"),
        "../../partida.mp4",
        tmp_path / "work",
        frozenset({".mp4"}),
        reported_size=5,
    )

    assert destination.parent == (tmp_path / "work").resolve()
    assert destination.name != "partida.mp4"
    assert destination.read_bytes() == b"video"


def test_cleanup_does_not_remove_file_outside_controlled_dir(tmp_path: Path) -> None:
    controlled = tmp_path / "work"
    controlled.mkdir()
    external = tmp_path / "resultado.mp4"
    external.write_bytes(b"resultado")

    remove_temporary_file(external, controlled)

    assert external.exists()

