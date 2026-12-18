from __future__ import annotations

from io import BytesIO
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest

from app import web
from app.runner import ExecutionStatus, PipelineResult
from app.validation import ValidationError


class UploadedBytes(BytesIO):
    def __init__(self, content: bytes, name: str) -> None:
        super().__init__(content)
        self.name = name
        self.size = len(content)


def test_dashboard_exposes_real_idle_state() -> None:
    entrypoint = Path(__file__).resolve().parents[1] / "streamlit_app.py"
    app = AppTest.from_file(entrypoint).run(timeout=10)

    assert not app.exception
    assert app.selectbox[0].value == "CPU — recomendado"
    assert app.button[0].disabled is True
    assert "3. Resultado" in [subheader.value for subheader in app.subheader]


def test_process_submission_updates_state_and_cleans_uploads(
    tmp_path: Path,
) -> None:
    session_dir = tmp_path / "work" / "session"
    input_path = session_dir / "entrada.mp4"
    model_path = session_dir / "modelo.pt"
    expected = PipelineResult(
        status=ExecutionStatus.COMPLETED,
        elapsed_seconds=1.25,
        output_path=tmp_path / "resultado.mp4",
    )
    state: dict[str, object] = {}

    with (
        patch("app.web.st.session_state", state),
        patch(
            "app.web.save_uploaded_file", side_effect=[input_path, model_path]
        ),
        patch("app.web.PipelineRunner.execute", return_value=expected),
        patch("app.web.remove_temporary_file") as cleanup,
    ):
        result = web._process_submission(
            UploadedBytes(b"video", "partida.mp4"),
            UploadedBytes(b"modelo", "modelo.pt"),
            "cpu",
            session_dir,
        )

    assert result is expected
    assert state["status"] == ExecutionStatus.COMPLETED
    assert state["result"] is expected
    cleanup.assert_any_call(input_path, session_dir)
    cleanup.assert_any_call(model_path, session_dir)


def test_invalid_upload_becomes_failed_state_without_running_pipeline(
    tmp_path: Path,
) -> None:
    state: dict[str, object] = {}

    with (
        patch("app.web.st.session_state", state),
        patch(
            "app.web.save_uploaded_file",
            side_effect=ValidationError("O arquivo não pôde ser aberto como vídeo."),
        ),
        patch("app.web.PipelineRunner.execute") as execute,
        patch("app.web.remove_temporary_file"),
    ):
        result = web._process_submission(
            UploadedBytes(b"invalido", "partida.mp4"),
            UploadedBytes(b"modelo", "modelo.pt"),
            "cpu",
            tmp_path / "session",
        )

    assert result.status == ExecutionStatus.FAILED
    assert result.message == "O arquivo não pôde ser aberto como vídeo."
    assert state["status"] == ExecutionStatus.FAILED
    execute.assert_not_called()


def test_process_submission_accepts_default_local_model(tmp_path: Path) -> None:
    session_dir = tmp_path / "work" / "session"
    input_path = session_dir / "entrada.mp4"
    copied_model_path = session_dir / "modelo.pt"
    default_model_path = tmp_path / "models" / "yolov8n.pt"
    default_model_path.parent.mkdir()
    default_model_path.write_bytes(b"modelo")
    expected = PipelineResult(
        status=ExecutionStatus.COMPLETED,
        elapsed_seconds=0.5,
        output_path=tmp_path / "resultado.mp4",
    )
    state: dict[str, object] = {}

    with (
        patch("app.web.st.session_state", state),
        patch(
            "app.web.save_uploaded_file",
            side_effect=[input_path, copied_model_path],
        ) as save_upload,
        patch("app.web.PipelineRunner.execute", return_value=expected),
        patch("app.web.remove_temporary_file"),
    ):
        result = web._process_submission(
            UploadedBytes(b"video", "partida.mp4"),
            None,
            "cpu",
            session_dir,
            default_model_path,
        )

    assert result is expected
    assert save_upload.call_count == 2


def _render_result_script(output: str, override: bool, codec: str | None) -> None:
    from pathlib import Path
    from unittest.mock import patch

    from app import web
    from app.runner import ExecutionStatus, PipelineResult

    result = PipelineResult(
        status=ExecutionStatus.COMPLETED,
        elapsed_seconds=1.0,
        output_path=Path(output),
    )
    if override:
        with patch("app.web.read_video_codec", return_value=codec):
            web._render_result(result)
    else:
        web._render_result(result)


def _run_result(output: Path, override: bool = False, codec: str | None = None):
    return AppTest.from_function(
        _render_result_script, args=(str(output), override, codec)
    ).run(timeout=10)


def _write_mp4v_video(path: Path) -> Path:
    import cv2
    import numpy as np

    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"mp4v"), 5.0, (32, 32))
    assert writer.isOpened()
    for _ in range(2):
        writer.write(np.zeros((32, 32, 3), dtype=np.uint8))
    writer.release()
    return path


def test_result_warns_when_codec_is_not_browser_playable(tmp_path: Path) -> None:
    app = _run_result(_write_mp4v_video(tmp_path / "resultado.mp4"))

    assert not app.exception
    expected = (
        "O navegador pode não reproduzir este vídeo (codec FMP4). Use o botão "
        '"Baixar vídeo anotado" para assistir em um reprodutor local.'
    )
    assert [warning.value for warning in app.warning] == [expected]
    assert len(app.get("download_button")) == 1


def test_result_does_not_warn_for_browser_playable_codec(tmp_path: Path) -> None:
    app = _run_result(
        _write_mp4v_video(tmp_path / "resultado.mp4"), override=True, codec="avc1"
    )

    assert not app.exception
    assert len(app.warning) == 0
    assert len(app.get("download_button")) == 1


def test_result_warns_when_codec_is_unknown(tmp_path: Path) -> None:
    app = _run_result(
        _write_mp4v_video(tmp_path / "resultado.mp4"), override=True, codec=None
    )

    assert not app.exception
    expected = (
        "Não foi possível identificar o codec deste vídeo, e o navegador pode não "
        'reproduzi-lo. Use o botão "Baixar vídeo anotado" para assistir em um '
        "reprodutor local."
    )
    assert [warning.value for warning in app.warning] == [expected]


def _capture_download_script(output: str, record: str) -> None:
    import hashlib
    import json
    from pathlib import Path
    from unittest.mock import patch

    from app import web
    from app.runner import ExecutionStatus, PipelineResult

    original = web.st.download_button

    def capture(label: str, data: object, **kwargs: object) -> object:
        content = data.read() if hasattr(data, "read") else data
        assert isinstance(content, bytes)
        Path(record).write_text(
            json.dumps(
                {
                    "sha256": hashlib.sha256(content).hexdigest(),
                    "size": len(content),
                    "file_name": kwargs.get("file_name"),
                    "mime": kwargs.get("mime"),
                }
            ),
            encoding="utf-8",
        )
        return original(label, data=content, **kwargs)

    result = PipelineResult(
        status=ExecutionStatus.COMPLETED,
        elapsed_seconds=1.0,
        output_path=Path(output),
    )
    with patch("app.web.st.download_button", side_effect=capture):
        web._render_result(result)


def test_download_button_serves_exact_output_bytes(tmp_path: Path) -> None:
    import hashlib
    import json

    output = _write_mp4v_video(tmp_path / "resultado.mp4")
    record = tmp_path / "download.json"

    app = AppTest.from_function(
        _capture_download_script, args=(str(output), str(record))
    ).run(timeout=10)

    assert not app.exception
    assert len(app.get("download_button")) == 1
    served = json.loads(record.read_text(encoding="utf-8"))
    expected = output.read_bytes()
    assert served == {
        "sha256": hashlib.sha256(expected).hexdigest(),
        "size": len(expected),
        "file_name": "resultado.mp4",
        "mime": "video/mp4",
    }


def test_format_bytes_uses_measured_units() -> None:
    assert web._format_bytes(512) == "512 B"
    assert web._format_bytes(2048) == "2.0 KB"
    assert web._format_bytes(2 * 1024 * 1024) == "2.0 MB"
