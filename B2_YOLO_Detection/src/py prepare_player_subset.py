'''从现有划分里抽取 160/20/20 张含 Player 标注的图片，将类别 3 改为 0，并生成单类别 data.yaml'''
from pathlib import Path
import random
import shutil

source = Path("/mnt/hgfs/Yolo Data/Basketball Players.v25i.yolov8")
output = Path("/mnt/hgfs/Yolo Data/Basketball-Players-Player-200")
targets = {"train": 160, "valid": 20, "test": 20}
extensions = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}

if output.exists():
    raise SystemExit(f"输出目录已存在，请先改名或移走：{output}")

random.seed(42)

for split, target_count in targets.items():
    image_dir = source / split / "images"
    label_dir = source / split / "labels"
    candidates = []

    for image_path in image_dir.iterdir():
        if image_path.suffix.lower() not in extensions:
            continue

        label_path = label_dir / f"{image_path.stem}.txt"
        if not label_path.exists():
            continue

        player_rows = []
        for line in label_path.read_text(encoding="utf-8").splitlines():
            fields = line.split()
            if fields and fields[0] == "3":
                fields[0] = "0"
                player_rows.append(" ".join(fields))

        if player_rows:
            candidates.append((image_path, player_rows))

    if len(candidates) < target_count:
        raise SystemExit(
            f"{split} 只有 {len(candidates)} 张含 Player 标注，"
            f"少于需要的 {target_count} 张。"
        )

    for image_path, player_rows in random.sample(candidates, target_count):
        new_image_dir = output / split / "images"
        new_label_dir = output / split / "labels"
        new_image_dir.mkdir(parents=True, exist_ok=True)
        new_label_dir.mkdir(parents=True, exist_ok=True)

        shutil.copy2(image_path, new_image_dir / image_path.name)
        (new_label_dir / f"{image_path.stem}.txt").write_text(
            "\n".join(player_rows) + "\n",
            encoding="utf-8",
        )

(output / "data.yaml").write_text(
    "train: train/images\n"
    "val: valid/images\n"
    "test: test/images\n\n"
    "nc: 1\n"
    "names: ['Player']\n",
    encoding="utf-8",
)

print(f"完成：{output}")
print("train 160 张，valid 20 张，test 20 张，类别为 Player（编号 0）。")
