"""Sample a video into PNG images and a CSV index of their source frames."""

import argparse
import csv
import logging
import math
import re
import shutil
import stat
from dataclasses import dataclass
from pathlib import Path
from tempfile import TemporaryDirectory

import cv2

PROJECT_ROOT = Path(__file__).resolve().parents[2]
VIDEO_PATH = PROJECT_ROOT / "datasets/raw/videos/combat.mp4"
OUTPUT_DIR = PROJECT_ROOT / "datasets/processed/frames/combat"
TARGET_FPS = 0.5
LOGGER = logging.getLogger(__name__)


@dataclass(frozen=True)
class ExtractionResult:
    source_fps: float
    frame_interval: int
    width: int
    height: int
    reported_frames: int | None
    processed: int
    saved: int


def extract_frames(
    video_path: Path, output_dir: Path, target_fps: float = TARGET_FPS
) -> ExtractionResult:
    """Decode a video sequentially and save frame zero and every nth frame."""
    if not math.isfinite(target_fps) or target_fps <= 0:
        raise ValueError("Target FPS must be finite and greater than zero.")
    if not video_path.is_file():
        raise FileNotFoundError(f"Source video does not exist or is not a file: {video_path}")

    capture = cv2.VideoCapture()
    try:
        if not capture.open(str(video_path)):
            raise ValueError(f"OpenCV could not open the source video: {video_path}")
        source_fps = capture.get(cv2.CAP_PROP_FPS)
        if not math.isfinite(source_fps) or source_fps <= 0:
            raise ValueError(f"Invalid source video FPS for {video_path}: {source_fps}")
        ratio = source_fps / target_fps
        if not math.isfinite(ratio):
            raise ValueError("Target FPS is too small to calculate a frame interval.")
        frame_interval = max(1, round(ratio))

        output_dir.parent.mkdir(parents=True, exist_ok=True)
        with TemporaryDirectory(prefix=f".{output_dir.name}-", dir=output_dir.parent) as staging:
            stage_dir = Path(staging)
            result = _write_dataset(capture, stage_dir, source_fps, frame_interval)
            _publish_dataset(stage_dir, output_dir)
            return result
    finally:
        capture.release()


def _write_dataset(
    capture: cv2.VideoCapture, directory: Path, source_fps: float, frame_interval: int
) -> ExtractionResult:
    frame_count = capture.get(cv2.CAP_PROP_FRAME_COUNT)
    reported_frames = int(frame_count) if math.isfinite(frame_count) and frame_count >= 1 else None
    processed = saved = 0
    source_width = source_height = 0

    with (directory / "metadata.csv").open("w", newline="", encoding="utf-8") as metadata:
        writer = csv.writer(metadata)
        writer.writerow(("filename", "frame_index", "timestamp_seconds", "width", "height"))
        while True:
            ok, frame = capture.read()
            if not ok:
                break
            if processed % frame_interval == 0:
                filename = f"frame_{processed:06d}.png"
                height, width = frame.shape[:2]
                if processed == 0:
                    source_width, source_height = width, height
                if not cv2.imwrite(str(directory / filename), frame):
                    raise OSError(f"Could not write image: {filename}")
                writer.writerow((filename, processed, processed / source_fps, width, height))
                saved += 1
            processed += 1

    if processed == 0:
        raise ValueError("The source video contains no decodable frames.")
    return ExtractionResult(
        source_fps, frame_interval, source_width, source_height, reported_frames, processed, saved
    )


def _publish_dataset(stage_dir: Path, output_dir: Path) -> None:
    """Publish only a complete dataset and preserve the previous run on failure."""
    lock = output_dir.with_name(f".{output_dir.name}.lock")
    backup = stage_dir.with_name(f"{stage_dir.name}.previous")
    try:
        lock.mkdir()
    except FileExistsError as error:
        raise OSError(f"Output directory is locked: {lock}") from error
    try:
        if output_dir.exists() or output_dir.is_symlink():
            attributes = getattr(output_dir.lstat(), "st_file_attributes", 0)
            is_reparse_point = attributes & stat.FILE_ATTRIBUTE_REPARSE_POINT
            if is_reparse_point or output_dir.is_symlink() or not output_dir.is_dir():
                raise ValueError(f"Output must be a regular directory: {output_dir}")
            entries = list(output_dir.iterdir())
            if entries and not (output_dir / "metadata.csv").is_file():
                raise ValueError(f"Output contains unrelated files: {output_dir}")
            for item in entries:
                if not item.is_file() or item.is_symlink() or not re.fullmatch(
                    r"metadata\.csv|frame_\d{6,}\.png", item.name
                ):
                    raise ValueError(f"Output contains an unrelated file: {item}")
            output_dir.rename(backup)
        try:
            stage_dir.rename(output_dir)
        except OSError:
            if backup.exists():
                backup.rename(output_dir)
            raise
        if backup.exists():
            try:
                shutil.rmtree(backup)
            except OSError as error:
                LOGGER.warning(
                    "Dataset published. Could not remove previous output at %s: %s", backup, error
                )
    finally:
        lock.rmdir()


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", type=Path, default=VIDEO_PATH, help="Source video path")
    parser.add_argument("--output-dir", type=Path, help="Dataset directory")
    parser.add_argument("--target-fps", type=float, default=TARGET_FPS, help="Requested sampling rate")
    args = parser.parse_args()
    output_dir = args.output_dir or OUTPUT_DIR.with_name(args.video.stem or OUTPUT_DIR.name)

    try:
        result = extract_frames(args.video, output_dir, args.target_fps)
    except (ValueError, OSError, cv2.error) as error:
        parser.exit(1, f"Frame extraction failed: {error}\n")

    print("Maple Automated Lab | Frame Extraction")
    print(f"Source: {args.video.name}")
    print(f"Resolution: {result.width}x{result.height}")
    print(f"Original FPS: {result.source_fps:g}")
    print(f"Target FPS: {args.target_fps:g}")
    print(f"Frame interval: {result.frame_interval}")
    print(f"Total frames processed: {result.processed}")
    if result.reported_frames is not None and result.reported_frames != result.processed:
        print(f"Container reports {result.reported_frames} frames. Only decoded frames were sampled.")
    print(f"Total frames extracted: {result.saved}")
    print(f"Metadata export: {output_dir / 'metadata.csv'}")


if __name__ == "__main__":
    main()
