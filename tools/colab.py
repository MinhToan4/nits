r"""Run the Colab CLI without colab.exe (Windows App Control blocks the .exe).

Usage:  D:\NITS\tools\colabenv\Scripts\python.exe D:\NITS\tools\colab.py <colab args>
Example: ... colab.py new --gpu T4 -s nits

Several Google accounts in parallel: set COLAB_PROFILE_DIR to a folder of your choice BEFORE running;
the CLI then keeps that account's token and sessions inside it (default account = your normal profile).
    $env:COLAB_PROFILE_DIR = "D:\NITS\tools\acct_ultra"
The folder holds a login token: do not share or publish it.
"""
import os
import sys

_profile = os.environ.get("COLAB_PROFILE_DIR")
if _profile:
    os.makedirs(_profile, exist_ok=True)
    os.environ["USERPROFILE"] = _profile  # os.path.expanduser("~") on Windows reads USERPROFILE
    os.environ["HOME"] = _profile

import re  # noqa: E402
import subprocess  # noqa: E402
import webbrowser  # noqa: E402


class _LoginUrlTee:
    """Pass-through for stdout/stderr. When the Google login URL is printed, copy it to the Windows
    clipboard (clip.exe) and open it in the browser (unless COLAB_NO_BROWSER=1), so it never has to be
    copied by hand from a wrapped terminal."""

    def __init__(self, stream):
        self._s, self._buf, self._done = stream, "", False

    def write(self, text):
        self._s.write(text)
        if not self._done:
            self._buf += text
            m = re.search(r"https://accounts\.google\.com/o/oauth2/auth\S*(?:\s+\S*)*?(?=\s*After approving|\Z)", self._buf)
            if m and "After approving" in self._buf:
                url = re.sub(r"\s+", "", m.group(0))
                self._done = True
                try:
                    subprocess.run(["clip"], input=url.encode("utf-16le"), check=False, timeout=10)
                    self._s.write("\n[colab.py] Login link copied to the clipboard.\n")
                except Exception:
                    pass
                if os.environ.get("COLAB_NO_BROWSER") != "1":
                    webbrowser.open(url)
        return len(text)

    def __getattr__(self, name):
        return getattr(self._s, name)


sys.stdout = _LoginUrlTee(sys.stdout)

from colab_cli.cli import main  # noqa: E402  (import after the profile is redirected)

if __name__ == "__main__":
    sys.argv[0] = "colab"
    main()
