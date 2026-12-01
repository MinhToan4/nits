"""Download the catalogued tutorial videos that have VERIFIED incorrect-form timestamps (personal research use, kept local)."""
import json, subprocess, sys
from pathlib import Path
cat = json.load(open(r"D:\NITS\data\tutorial_catalog.json", encoding="utf-8"))
picks = [2, 3, 5, 7, 8, 13, 20, 23, 25, 33, 34, 32, 36, 37, 38, 39, 42, 48, 51]  # SHORT single-action videos (<= 3:40)
out = Path(r"D:\NITS\data\tutorials"); out.mkdir(exist_ok=True)
for i in picks:
    dst = out / f"t{i:02d}.mp4"
    if dst.exists() and dst.stat().st_size > 1_000_000 and not (out / f"t{i:02d}.mp4.part").exists():
        print("have", i, flush=True); continue
    cmd = [sys.executable, "-m", "yt_dlp", "--js-runtimes", "node", "-f", "best[height<=720]/best", "--no-playlist", "--no-progress",
           "--socket-timeout", "40", "--retries", "30", "--fragment-retries", "30", "--continue",
           "-o", str(out / f"t{i:02d}.%(ext)s"), cat[i]["url"]]
    for attempt in range(3):
        r = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
        ok = dst.exists() and not (out / f"t{i:02d}.mp4.part").exists()
        print(f"t{i:02d} attempt {attempt+1} rc={r.returncode} ok={ok} {cat[i]['title'][:50]}", flush=True)
        if ok: break
        print("   ", (r.stdout + r.stderr).strip().splitlines()[-1][:200], flush=True)
print("FETCH_DONE", flush=True)
