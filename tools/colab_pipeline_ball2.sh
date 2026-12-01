#!/bin/bash
cd /d/NITS; export MSYS_NO_PATHCONV=1 PYTHONIOENCODING=utf-8; C="./tools/colabenv/Scripts/python.exe tools/colab.py"
$C new --gpu T4 -s nits5 < /dev/null || exit 1
$C upload -s nits5 tools/colab_payload.zip /content/payload.zip < /dev/null || { $C stop -s nits5 < /dev/null; exit 1; }
$C install -s nits5 onnxruntime-gpu huggingface_hub opencv-python-headless < /dev/null > /dev/null 2>&1
$C exec -s nits5 -f tools/colab_test_ballmodel.py --timeout 3000 < /dev/null > tools/colab_ball2_exec.log 2>&1
$C exec -s nits5 --timeout 200 -f tools/_colab_zip_ball2.py < /dev/null > /dev/null 2>&1
$C download -s nits5 /content/ball2_out.zip data/pose2/ball2_out.zip < /dev/null
$C stop -s nits5 < /dev/null
echo PIPELINE_FINISHED
