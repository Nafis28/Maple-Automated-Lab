from pathlib import Path
import shutil

DATASET_ROOT = Path("datasets")
YOLO_ROOT = DATASET_ROOT / "yolo"

DATASETS = {
    "skill": "train",
    "combat": "val",
}


def prepare_dataset(dataset_name, split):
    for name in (dataset_name, split):
        if not name or Path(name).name != name or name == "..":
            raise ValueError(f"Expected a directory name, got {name!r}")

    image_dir = DATASET_ROOT / "processed" / "frames" / dataset_name
    label_dir = DATASET_ROOT / "annotations" / dataset_name
    output_images = YOLO_ROOT / "images" / split
    output_labels = YOLO_ROOT / "labels" / split

    # Check that both sources can be listed before replacing an existing split.
    next(image_dir.iterdir(), None)
    next(label_dir.iterdir(), None)

    for destination in (output_images, output_labels):
        if destination.resolve() != destination.absolute():
            raise ValueError(f"Output path must stay within the dataset: {destination}")
        destination.parent.mkdir(parents=True, exist_ok=True)

    # Build the whole split before replacing either output directory.
    staging = YOLO_ROOT / f".{split}.staging"
    staging.mkdir()
    staged_images = staging / "images"
    staged_labels = staging / "labels"
    backup_dir = staging / "previous"
    copied_stems = set()
    missing_images = 0
    published = False

    try:
        staged_images.mkdir()
        staged_labels.mkdir()
        for label_file in sorted(label_dir.glob("frame_*.txt")):
            image_file = image_dir / f"{label_file.stem}.png"
            if not image_file.is_file():
                print(f"Missing image for {label_file}: {image_file}")
                missing_images += 1
                continue

            stem = f"{dataset_name}_{label_file.stem}"
            shutil.copy2(image_file, staged_images / f"{stem}.png")
            shutil.copy2(label_file, staged_labels / f"{stem}.txt")
            copied_stems.add(stem)

        outputs = (
            (staged_images, output_images, ".png"),
            (staged_labels, output_labels, ".txt"),
        )
        backup_dir.mkdir()
        _publish_split(outputs, backup_dir, copied_stems)
        published = True
    finally:
        # Keep backups available if a filesystem error prevents rollback.
        if published or not backup_dir.exists() or not any(backup_dir.iterdir()):
            shutil.rmtree(staging)

    print(
        f"{dataset_name} ({split}) copied {len(copied_stems)} pairs. "
        f"Missing images: {missing_images}"
    )


def _publish_split(outputs, backup_dir, copied_stems):
    backups = []
    installed = []
    try:
        for staged, destination, suffix in outputs:
            if destination.exists():
                for path in destination.iterdir():
                    if not path.is_file() or path.is_symlink() or path.suffix.lower() != suffix:
                        raise ValueError(f"Unexpected file in dataset output: {path}")
                backup = backup_dir / staged.name
                destination.rename(backup)
                backups.append((backup, destination))
            staged.rename(destination)
            installed.append((destination, staged))

        for _, destination, suffix in outputs:
            expected = {f"{stem}{suffix}" for stem in copied_stems}
            actual = {path.name for path in destination.iterdir()}
            if actual != expected:
                raise OSError(f"Output files do not match the copied pairs: {destination}")
    except BaseException:
        for destination, staged in reversed(installed):
            destination.rename(staged)
        for backup, destination in reversed(backups):
            backup.rename(destination)
        raise


def main():
    for dataset_name, split in DATASETS.items():
        prepare_dataset(dataset_name, split)


if __name__ == "__main__":
    main()
