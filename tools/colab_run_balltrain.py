import glob, os, subprocess, sys, zipfile
from pathlib import Path
dest = Path("/content/nits").resolve(); dest.mkdir(exist_ok=True)
for zp in sorted(glob.glob("/content/bt_*.zip")):
    with zipfile.ZipFile(zp) as z:
        for it in z.infolist():
            if not (dest / it.filename).resolve().is_relative_to(dest): raise ValueError("path traversal")
        z.extractall(dest)
print("EXTRACTED", len(list(dest.rglob("*"))), flush=True)
r = subprocess.run([sys.executable, "/content/nits/tools/colab_train_ball.py", "--dataset", "/content/nits/data/datasets/ball_hoop",
    "--settings", "/content/nits/src/rules/ball_training_thresholds.yaml", "--clips", "/content/nits/data/open", "--output", "/content/ball_training"])
print("TRAIN_RC", r.returncode, flush=True)
subprocess.run("cd /content && zip -qr ball_training_results.zip ball_training -x '*.pt' ; ls -la /content/ball_training | head -20", shell=True)
print("DONE", flush=True)
