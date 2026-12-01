r"""One-command Colab health check (run this FIRST in any new session).

    D:\NITS\tools\colabenv\Scripts\python.exe D:\NITS\tools\colab_check.py

For each account profile (default + ultra) it reports: token file present, token has refresh_token (=> no re-login needed),
and whether the CLI can talk to Colab right now (`colab sessions`). It never prints secret values."""
import json
import os
import subprocess
import sys
from pathlib import Path

PY = r"D:\NITS\tools\colabenv\Scripts\python.exe"
WRAP = r"D:\NITS\tools\colab.py"
PROFILES = {
    "default (tai khoan chinh)": (None, Path.home() / ".config/colab-cli/token.json"),
    "ultra (tai khoan thu hai)": (r"D:\NITS\tools\acct_ultra", Path(r"D:\NITS\tools\acct_ultra\.config\colab-cli\token.json")),
}
for name, (profile, tok) in PROFILES.items():
    print(f"== {name}")
    if tok.exists():
        d = json.loads(tok.read_text(encoding="utf-8"))
        print(f"   token file: {tok}  | refresh_token: {'YES (tu dong lam moi, khong can dang nhap lai)' if d.get('refresh_token') else 'NO -> can dang nhap lai'}")
    else:
        print(f"   token file: MISSING ({tok}) -> can dang nhap (xem COLAB_HUONG_DAN.md muc 4)")
    env = dict(os.environ, PYTHONIOENCODING="utf-8", MSYS_NO_PATHCONV="1", COLAB_NO_BROWSER="1")
    if profile: env["COLAB_PROFILE_DIR"] = profile
    else: env.pop("COLAB_PROFILE_DIR", None)
    try:
        r = subprocess.run([PY, WRAP, "sessions"], env=env, capture_output=True, text=True, timeout=90, stdin=subprocess.DEVNULL)
        out = (r.stdout + r.stderr).strip().splitlines()
        if any("authorize colab-cli" in l or "Enter the authorization code" in l for l in out):
            print("   KET NOI: CHUA DANG NHAP (CLI doi ma xac thuc)")
        else:
            print("   KET NOI: OK |", " ; ".join(l.strip()[:100] for l in out[-4:]) or "(khong co phien)")
    except subprocess.TimeoutExpired:
        print("   KET NOI: het thoi gian cho (Colab cham hoac mat mang)")
