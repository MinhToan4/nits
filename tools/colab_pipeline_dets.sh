#!/bin/bash
cd /d/NITS; export MSYS_NO_PATHCONV=1; C="./tools/colabenv/Scripts/python.exe tools/colab.py"
$C new --gpu T4 -s nits3 < /dev/null || exit 1
$C upload -s nits3 tools/colab_payload.zip /content/payload.zip < /dev/null || { $C stop -s nits3 < /dev/null; exit 1; }
$C install -s nits3 onnxruntime-gpu rtmlib opencv-python-headless scipy pyyaml < /dev/null
$C exec -s nits3 -f tools/colab_dump_dets.py --timeout 3000 < /dev/null
$C exec -s nits3 --timeout 200 -f tools/_colab_zip_dets.py < /dev/null
$C download -s nits3 /content/dets_out.zip data/pose2/dets_out.zip < /dev/null
$C stop -s nits3 < /dev/null
echo PIPELINE_FINISHED
