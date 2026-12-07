"""RF-DETR-only rerun of tools/colab_run_posecmp.py, ON COLAB ONLY."""
import os
os.environ["POSECMP_VARIANTS"] = "rfdetr"
exec(open("/content/colab_run_posecmp.py", encoding="utf-8").read())
