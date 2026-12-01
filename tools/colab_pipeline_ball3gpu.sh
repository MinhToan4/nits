#!/bin/bash
cd /d/NITS; export MSYS_NO_PATHCONV=1 PYTHONIOENCODING=utf-8; C="./tools/colabenv/Scripts/python.exe tools/colab.py"
$C new --gpu T4 -s nits8 < /dev/null || exit 1
$C upload -s nits8 tools/colab_payload.zip /content/payload.zip < /dev/null || { $C stop -s nits8 < /dev/null; exit 1; }
$C install -s nits8 onnxruntime-gpu huggingface_hub opencv-python-headless < /dev/null > /dev/null 2>&1
$C exec -s nits8 -f tools/colab_test_ballmodel3.py --timeout 3000 < /dev/null > tools/colab_ball3gpu_exec.log 2>&1
$C download -s nits8 /content/ball3_out.zip data/pose2/ball3gpu_out.zip < /dev/null
$C stop -s nits8 < /dev/null
echo PIPELINE_FINISHED
