#!/bin/bash
# Full Colab pose run in ONE script: create session, upload, install, run, zip, download immediately.
cd /d/NITS; export MSYS_NO_PATHCONV=1; PY=./tools/colabenv/Scripts/python.exe; C="$PY tools/colab.py"
set -x
$C new --gpu T4 -s nits2 < /dev/null || exit 1
$C upload -s nits2 tools/colab_payload.zip /content/payload.zip < /dev/null || exit 1
$C install -s nits2 onnxruntime-gpu rtmlib opencv-python-headless scipy pyyaml < /dev/null || exit 1
$C exec -s nits2 -f tools/colab_run_pose.py --timeout 5400 < /dev/null
$C exec -s nits2 --timeout 200 -f tools/_colab_zip.py < /dev/null
$C download -s nits2 /content/pose2_out.zip data/pose2/pose2_out.zip < /dev/null
$C stop -s nits2 < /dev/null
echo PIPELINE_FINISHED
