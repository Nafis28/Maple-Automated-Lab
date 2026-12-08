# Maple-Automated-Lab

**Computer vision, dataset engineering and machine learning for 2D game environments**


**Disclaimer: This project is developed solely for educational, research, and learning purposes and is not intended for commercial use.**



![Python](https://img.shields.io/badge/Python-3.11-blue) ![PyTorch](https://img.shields.io/badge/PyTorch-2.11-orange) ![CUDA](https://img.shields.io/badge/CUDA-12.8-green) ![Status](https://img.shields.io/badge/Status-Dataset%20prepared-blue)

Maple-Automated-Lab is an applied AI research and engineering project that converts recorded MapleStory GMS gameplay into structured visual datasets. The project investigates object detection, spatial perception, temporal action recognition and predictive modelling using GPU-accelerated machine learning.

The current implementation focuses on reproducible video ingestion, frame sampling, bounding-box annotation and dataset preparation. A custom detector, **MapleVision v1**, is the next experimental milestone; no trained model or inference accuracy is claimed yet.

## Visual dataset examples

![Annotated skill recording](docs/assets/skill-annotated.jpg)
*Training example: player, monsters, climbable structures and dropped item annotations.*

![Annotated combat recording](docs/assets/combat-annotated.jpg)
*Validation example: combat, overlapping entities and a small dropped item. These are dataset annotations, not model predictions. Chat and character-name regions are masked in these documentation copies only.*

## Architecture

```mermaid
flowchart TD
    A[Recorded gameplay] --> B[OpenCV video ingestion]
    B --> C[Temporal frame sampling]
    C --> D[Original PNG frames and CSV metadata]
    D --> E[YOLO annotations and visual QA]
    E --> F[Dataset builder: match, prefix, copy]
    F --> G[Skill: training]
    F --> H[Combat: validation]
    G --> I[YOLO11n transfer learning - planned]
    H --> I
    I --> J[Offline inference and evaluation - planned]
    J --> K[Tracking and temporal recognition - planned]
```

## Engineering milestones

| ID | Component | Status |
|---|---|---|
| ENV-001 | Python environment, CUDA runtime and tensor validation | Complete |
| DATA-001 | Video ingestion and frame decoding | Complete |
| DATA-002 | Automated frame extraction and metadata | Complete |
| DATA-003 | Annotation exports and structural dataset checks | Complete; flagged visual QA outstanding |
| CV-001 | Recording-based dataset preparation | Builder executed successfully |
| CV-002 | MapleVision v1 transfer learning | Planned |
| CV-003 | Model evaluation | Planned |
| CV-004 | Offline video inference | Planned |
| CV-005 | Multi-frame object tracking | Planned |
| ML-001 | Temporal action classification | Planned |

## Computational environment

| Component | Validated configuration |
|---|---|
| OS | Windows 11 Pro |
| CPU | AMD Ryzen 5 7600 |
| GPU | NVIDIA GeForce RTX 3060, 12 GiB VRAM |
| Python | 3.11.15 |
| PyTorch | 2.11.0+cu128 |
| CUDA build | 12.8 |
| OpenCV | 5.1.0 |
| Ultralytics | 8.4.230 |

CUDA execution was verified with vector operations and matrix multiplication. CPU/GPU consistency checks returned `True` for the tested element-wise multiplication and small matrix multiplication. A 2000 x 2000 FP32 GPU matrix multiplication also completed successfully; timing benchmarks have not yet been performed.

## Data pipeline

### Video ingestion and temporal sampling

The initial recording, `skill.mp4`, contains walking, jumping, climbing, attacks and loot collection. OpenCV reported 2,858 frames at 30 FPS, 1280 x 720 resolution and an estimated duration of 95.27 seconds.

At a target sampling rate of 2 FPS, every 15th frame is retained (starting at index 0), producing 191 original PNG images. Frame timestamps are estimated as `frame_index / source_fps`. The second recording, `combat.mp4`, yielded 66 extracted images, of which 40 were selected and annotated for validation.

Example metadata (illustrative layout):

```csv
filename,frame_index,timestamp_seconds,width,height
frame_000000.png,0,0.0,1280,720
frame_000015.png,15,0.5,1280,720
frame_000030.png,30,1.0,1280,720
```

### Object taxonomy and annotation

The annotation workflow began with Make Sense AI and was expanded into YOLO-format annotation exports with visual previews and uncertainty reports. The five classes are fixed across both recordings:

| ID | Class | Definition | Training boxes | Validation boxes |
|---:|---|---|---:|---:|
| 0 | player | Controlled character sprite | 189 | 40 |
| 1 | monster | Enemy sprite (snails in current footage) | 676 | 112 |
| 2 | ladder | Rope ladders and hanging ropes | 614 | 123 |
| 3 | meso | Dropped currency | 69 | 15 |
| 4 | item | Dropped items, currently snail shells | 8 | 6 |
| | **Total** | | **1,556** | **296** |

Counts are from the exported annotation archives, before any subsequent manual corrections. Name tags, damage numbers, UI, unrelated players and NPCs are excluded from the intended taxonomy.

YOLO labels contain one row per object: `class_id center_x center_y width height`, with coordinates normalised by image dimensions. An actual example from the initial annotation export:

```text
0 0.524483 0.714554 0.039257 0.099057
1 0.674757 0.731814 0.029970 0.049529
1 0.704728 0.731814 0.029126 0.055532
```

For an image of width W and height H, the top-left pixel coordinate is `((cx - w/2)*W, (cy - h/2)*H)` and the bottom-right coordinate is `((cx + w/2)*W, (cy + h/2)*H)`.

### Dataset preparation and leakage prevention

The dataset builder associates annotation stems with original PNG files, prefixes filenames by recording, and copies matching pairs into YOLO training and validation directories. Unannotated combat frames are excluded. Previews containing rendered labels are never used as training inputs.

| Split | Recording | Images | Labels | Boxes in export |
|---|---|---:|---:|---:|
| Train | skill.mp4 | 191 | 191 | 1,556 |
| Validation | combat.mp4 | 40 | 40 | 296 |
| Total | | 231 | 231 | 1,852 |

Splitting by recording rather than randomly splitting adjacent frames reduces temporal leakage, but the current recordings share a similar map and enemy type. An independent final test recording is still required.

Actual builder execution:

```text
skill (train) copied 191 pairs. Missing images: 0
combat (val) copied 40 pairs. Missing images: 0
```

## Repository layout

Core workflow paths (local datasets and generated outputs are not intended for version control):

```text
Maple-Automated-Lab/
├── src/
│   ├── capture/
│   │   └── frame_extractor.py
│   └── data/
│       └── dataset_builder.py
├── datasets/                     # local data
│   ├── raw/videos/
│   ├── processed/frames/
│   ├── annotations/
│   └── yolo/
│       ├── data.yaml
│       ├── images/{train,val}/
│       └── labels/{train,val}/
├── docs/
│   ├── assets/
│   └── datasets/
├── tests/
├── requirements.txt
└── README.md
```

## Reproduce the pipeline

From the repository root on Windows PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install torch torchvision --index-url https://download.pytorch.org/whl/cu128
python -m pip install -r requirements.txt
python -m pip check
python -c "import torch, cv2; print(torch.__version__, cv2.__version__, torch.cuda.is_available())"
```

Use a compatible Python and NVIDIA driver. The dependency snapshot reflects the development environment; other platforms may require adjusted package versions. If PowerShell blocks activation, use `Set-ExecutionPolicy -ExecutionPolicy RemoteSigned -Scope Process`.

Supply your own permitted recordings and corresponding annotations in the paths shown above. Configure the frame extractor for the desired recording and sampling rate, then run:

```powershell
python -m src.capture.frame_extractor
python -m src.data.dataset_builder
```

Example local `datasets/yolo/data.yaml` (replace the path with your own absolute dataset path):

```yaml
path: C:/path/to/Maple-Automated-Lab/datasets/yolo
train: images/train
val: images/val
nc: 5
names:
  0: player
  1: monster
  2: ladder
  3: meso
  4: item
```

## Next experiment: MapleVision v1

Proposed baseline, not executed yet:

| Parameter | Value |
|---|---|
| Model | YOLO11n pretrained weights |
| Method | Transfer learning |
| Epochs | 50 |
| Image size | 960 |
| Batch size | 4 |
| Device | CUDA:0 |
| Seed | 42 |

Planned evaluation: class-wise precision and recall, mAP50, mAP50-95, confusion matrix, inference latency and qualitative failure analysis. Small-object performance and GPU memory utilisation will guide subsequent experiments.

## Limitations and research priorities

- 36 skill and 15 combat images were flagged in the exports for manual review; correction completion has not been confirmed.
- The dataset is small and temporally correlated, with substantial class imbalance (only eight training item boxes).
- Current footage does not represent the full variety of maps, monsters, character appearances or visual effects.
- File counts and matching pairs are verified; they do not establish semantic annotation accuracy.
- No model training, final test metrics or real-time inference performance has been measured.

Future work includes model-assisted annotation, broader independent recordings, object tracking, action recognition (walking, jumping, climbing, attacking and collection), model optimisation and experiment tracking.

## Scope and attribution

This is an independent educational and research project using offline gameplay recordings. It is not affiliated with Nexon. MapleStory and its game assets belong to their respective rights holders. Gameplay samples are included for illustrative research documentation; review applicable permissions and platform rules before public distribution. No live game control, packet injection or anti-cheat bypass is part of this implementation. Ultralytics and other dependencies retain their respective licenses; review their terms before redistribution.
