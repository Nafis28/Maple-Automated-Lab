# Maple Automated Lab

## DATA-002 — Automated frame extraction

From the project root in PowerShell, use the existing virtual environment to sample
`datasets/raw/videos/skill.mp4` at a target of 2 frames per second.

```powershell
.\.venv\Scripts\python.exe -m src.capture.frame_extractor
```

The extractor saves frame zero and then every `round(source_fps / target_fps)` frames,
with a minimum interval of one frame. The 30 FPS recording uses an interval of 15.
The 1280 × 720 PNGs and `metadata.csv` go into `datasets/processed/frames/skill/`.
The CSV records each image's filename, zero-based source frame index, estimated
timestamp in seconds, width, and height. Timestamps use the source frame index
divided by the source FPS.

The MP4 reports 2,858 frames. OpenCV and FFmpeg each decoded 2,857 frames in the
validation run. Sampling produced 191 images, ending at frame 2,850 (95.0 seconds).

Use `--video`, `--target-fps`, and `--output-dir` to configure a run. By default, each
video uses a folder named after the video file stem. A successful rerun replaces
the previous generated dataset in that folder. Keep annotations under
`datasets/annotations/`.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
```
