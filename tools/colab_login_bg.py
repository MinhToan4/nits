r"""Background (re-)login for a Google account; the login code is handed over through a file, so any agent/shell can finish it.
    python tools/colab_login_bg.py ultra      # second account  (profile D:\NITS\tools\acct_ultra, code file tools\acct_ultra_code.txt)
    python tools/colab_login_bg.py default    # main account    (profile C:\Users\<you>, code file tools\acct_default_code.txt)
It prints the login URL (also saved to tools\acct_<name>_login_url.txt), then waits up to 30 min for the code file."""
import builtins, os, re, sys, time
which = sys.argv[1] if len(sys.argv) > 1 else "ultra"
os.environ["COLAB_NO_BROWSER"] = "1"
if which == "ultra": os.environ["COLAB_PROFILE_DIR"] = r"D:\NITS\tools\acct_ultra"
else: os.environ.pop("COLAB_PROFILE_DIR", None)
CODE_FILE = rf"D:\NITS\tools\acct_{which}_code.txt"; URL_FILE = rf"D:\NITS\tools\acct_{which}_login_url.txt"
if os.path.exists(CODE_FILE): os.remove(CODE_FILE)
_buf = []
class _Tee:
    def __init__(s, st): s.st = st
    def write(s, t):
        s.st.write(t); _buf.append(t); txt = "".join(_buf)
        m = re.search(r"(https://accounts\.google\.com/o/oauth2/auth\S*(?:\s+\S+)*?)\s*After approving", txt)
        if m: open(URL_FILE, "w").write(re.sub(r"\s+", "", m.group(1)))
        return len(t)
    def __getattr__(s, n): return getattr(s.st, n)
sys.stderr = _Tee(sys.stderr); sys.stdout = _Tee(sys.stdout)
def _input(prompt=""):
    print(prompt, flush=True)
    for _ in range(1800):
        if os.path.exists(CODE_FILE):
            time.sleep(0.5); c = open(CODE_FILE, encoding="utf-8").read().strip(); os.remove(CODE_FILE); return c
        time.sleep(1)
    raise SystemExit("timed out waiting for the code")
builtins.input = _input
sys.argv = ["colab", "sessions"]
exec(compile(open(r"D:\NITS\tools\colab.py", encoding="utf-8").read(), "colab.py", "exec"), {"__name__": "__main__"})
