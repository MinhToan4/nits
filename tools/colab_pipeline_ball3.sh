#!/bin/bash
cd /d/NITS; export MSYS_NO_PATHCONV=1 PYTHONIOENCODING=utf-8; C="./tools/colabenv/Scripts/python.exe tools/colab.py"
$C new -s nits6 < /dev/null || exit 1
$C upload -s nits6 tools/colab_payload.zip /content/payload.zip < /dev/null || { $C stop -s nits6 < /dev/null; exit 1; }
$C install -s nits6 onnxruntime huggingface_hub opencv-python-headless < /dev/null > /dev/null 2>&1
$C exec -s nits6 -f tools/colab_test_ballmodel2.py --timeout 3000 < /dev/null > tools/colab_ball3_exec.log 2>&1
$C download -s nits6 /content/ball3_out.zip data/pose2/ball3_out.zip < /dev/null
$C stop -s nits6 < /dev/null
echo PIPELINE_FINISHED
