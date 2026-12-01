"""Merge the two Roboflow datasets into one YOLO dataset with UNIFIED classes: 0 = ball, 1 = hoop.
Hoops.v3i (robocon, CC BY 4.0): its class 0 = ball (small), class 1 = hoop (large)  [verified by box-size statistics]
basketball.v1i (034-ganesh..., CC BY 4.0): names ['Basketball Hoop','Basketball'] -> class 0 = hoop, class 1 = ball
Output: data/datasets/ball_hoop/{train,valid,test}/{images,labels} + data.yaml (+ SOURCES.txt for CC BY attribution)."""
import shutil
from pathlib import Path
ROOT = Path(r"D:\NITS\data"); OUT = ROOT / "datasets" / "ball_hoop"
SRC = {"hoops": (ROOT / "Hoops.v3i.yolov8", {"0": "0", "1": "1"}),
       "bb300": (ROOT / "basketball.v1i.yolov8", {"0": "1", "1": "0"})}
stats = {}
for split in ("train", "valid", "test"):
    (OUT / split / "images").mkdir(parents=True, exist_ok=True); (OUT / split / "labels").mkdir(parents=True, exist_ok=True)
    for tag, (d, mp) in SRC.items():
        for img in sorted((d / split / "images").glob("*")):
            lab = d / split / "labels" / (img.stem + ".txt")
            new = f"{tag}_{img.name}"
            shutil.copy2(img, OUT / split / "images" / new)
            lines = []
            if lab.exists():
                for l in lab.read_text().splitlines():
                    p = l.split()
                    if len(p) >= 5 and p[0] in mp: lines.append(" ".join([mp[p[0]]] + p[1:]))
            (OUT / split / "labels" / (Path(new).stem + ".txt")).write_text("\n".join(lines))
            for l in lines: stats[(split, l.split()[0])] = stats.get((split, l.split()[0]), 0) + 1
(OUT / "data.yaml").write_text(f"path: {OUT.as_posix()}\ntrain: train/images\nval: valid/images\ntest: test/images\nnc: 2\nnames: ['Basketball', 'Basketball Hoop']\n")
(OUT / "SOURCES.txt").write_text("Hoops v3 - robocon - https://universe.roboflow.com/robocon-qchql/hoops-chrie-ivyrc - CC BY 4.0\nbasketball v1 - 034-ganesh-kumar-m-v-cs-r2lwe - https://universe.roboflow.com/034-ganesh-kumar-m-v-cs-r2lwe/basketball-lhqoe - CC BY 4.0\n")
for k in sorted(stats): print(k, stats[k])
