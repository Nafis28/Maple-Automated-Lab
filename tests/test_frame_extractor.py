import csv
import subprocess
import sys

import cv2
import numpy as np
import pytest

from src.capture import frame_extractor


@pytest.fixture
def video(tmp_path):
    path = tmp_path / "source.avi"
    writer = cv2.VideoWriter(str(path), cv2.VideoWriter_fourcc(*"MJPG"), 10, (32, 24))
    assert writer.isOpened()
    try:
        for index in range(9):
            writer.write(np.full((24, 32, 3), index * 24, dtype=np.uint8))
    finally:
        writer.release()
    return path


def test_extracts_source_frames_with_metadata(video, tmp_path):
    output = tmp_path / "frames"

    frame_extractor.extract_frames(video, output, target_fps=4)

    with (output / "metadata.csv").open(newline="", encoding="utf-8") as metadata:
        rows = list(csv.DictReader(metadata))
    expected = [
        "frame_000000.png",
        "frame_000002.png",
        "frame_000004.png",
        "frame_000006.png",
        "frame_000008.png",
    ]
    assert [row["filename"] for row in rows] == expected
    assert sorted(image.name for image in output.glob("*.png")) == expected
    assert [int(row["frame_index"]) for row in rows] == [0, 2, 4, 6, 8]
    assert [float(row["timestamp_seconds"]) for row in rows] == [0, 0.2, 0.4, 0.6, 0.8]
    for row, intensity in zip(rows, [0, 48, 96, 144, 192], strict=True):
        image = cv2.imread(str(output / row["filename"]))
        assert image is not None
        assert image.shape[:2] == (int(row["height"]), int(row["width"])) == (24, 32)
        assert image.mean() == pytest.approx(intensity, abs=3)


def test_reports_decoded_count_when_container_count_differs(video, tmp_path, monkeypatch):
    capture = cv2.VideoCapture()

    class MismatchedCountCapture:
        def get(self, property_id):
            if property_id == cv2.CAP_PROP_FRAME_COUNT:
                return 10
            return capture.get(property_id)

        def __getattr__(self, name):
            return getattr(capture, name)

    monkeypatch.setattr(cv2, "VideoCapture", MismatchedCountCapture)

    result = frame_extractor.extract_frames(video, tmp_path / "frames", target_fps=2)

    assert result.reported_frames == 10
    assert result.processed == 9
    assert result.saved == 2


@pytest.mark.parametrize("exists", [False, True], ids=["missing", "unreadable"])
def test_rejects_invalid_video(tmp_path, exists):
    video = tmp_path / "invalid.mp4"
    if exists:
        video.write_text("This is not a video.", encoding="utf-8")
    output = tmp_path / "frames"

    with pytest.raises((FileNotFoundError, ValueError), match="video"):
        frame_extractor.extract_frames(video, output, target_fps=2)

    assert not output.exists()


@pytest.mark.parametrize("target_fps", [0, -1, float("nan"), float("inf")])
def test_rejects_invalid_sampling_rate(video, tmp_path, target_fps):
    output = tmp_path / "frames"

    with pytest.raises(ValueError, match="Target FPS"):
        frame_extractor.extract_frames(video, output, target_fps)

    assert not output.exists()


def test_rerun_replaces_previous_sample_set(video, tmp_path):
    output = tmp_path / "frames"
    frame_extractor.extract_frames(video, output, target_fps=5)

    frame_extractor.extract_frames(video, output, target_fps=2)

    assert sorted(image.name for image in output.glob("*.png")) == [
        "frame_000000.png",
        "frame_000005.png",
    ]
    with (output / "metadata.csv").open(newline="", encoding="utf-8") as metadata:
        assert [row["frame_index"] for row in csv.DictReader(metadata)] == ["0", "5"]


def test_failed_image_write_preserves_previous_dataset(video, tmp_path, monkeypatch):
    output = tmp_path / "frames"
    frame_extractor.extract_frames(video, output, target_fps=2)
    previous = {path.name: path.read_bytes() for path in output.iterdir()}

    monkeypatch.setattr(cv2, "imwrite", lambda *_: False)
    with pytest.raises(OSError, match="frame_000000.png"):
        frame_extractor.extract_frames(video, output, target_fps=5)

    assert {path.name: path.read_bytes() for path in output.iterdir()} == previous


def test_preserves_unrelated_output_files(video, tmp_path):
    output = tmp_path / "frames"
    output.mkdir()
    notes = output / "notes.txt"
    notes.write_text("Keep these notes.", encoding="utf-8")

    with pytest.raises(ValueError, match="unrelated"):
        frame_extractor.extract_frames(video, output, target_fps=2)

    assert notes.read_text(encoding="utf-8") == "Keep these notes."
    assert set(output.iterdir()) == {notes}


def test_cli_rejects_directory_as_video_without_traceback():
    result = subprocess.run(
        [sys.executable, "-B", "-m", "src.capture.frame_extractor", "--video", "."],
        capture_output=True,
        text=True,
        check=False,
    )

    assert result.returncode == 1
    assert "Source video" in result.stderr
    assert "Traceback" not in result.stderr


def test_backup_cleanup_failure_does_not_fail_publication(video, tmp_path, monkeypatch, caplog):
    output = tmp_path / "frames"
    frame_extractor.extract_frames(video, output, target_fps=5)
    remove_tree = frame_extractor.shutil.rmtree

    def remove_tree_with_locked_backup(path, *args, **kwargs):
        if str(path).endswith(".previous"):
            raise PermissionError("Previous dataset is locked")
        return remove_tree(path, *args, **kwargs)

    monkeypatch.setattr(frame_extractor.shutil, "rmtree", remove_tree_with_locked_backup)

    result = frame_extractor.extract_frames(video, output, target_fps=2)

    assert result.saved == 2
    assert len(list(output.glob("*.png"))) == 2
    backups = list(tmp_path.glob(".frames-*.previous"))
    assert len(backups) == 1
    assert str(backups[0]) in caplog.text
