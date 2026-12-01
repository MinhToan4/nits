#!/bin/bash
cd /d/NITS; export MSYS_NO_PATHCONV=1; C="./tools/colabenv/Scripts/python.exe tools/colab.py"
$C new --gpu T4 -s nits4 < /dev/null || exit 1
$C upload -s nits4 tools/colab_payload.zip /content/payload.zip < /dev/null || { $C stop -s nits4 < /dev/null; exit 1; }
$C install -s nits4 ultralytics onnxruntime-gpu rtmlib opencv-python-headless scipy < /dev/null
$C exec -s nits4 -f tools/colab_spike_sensors.py --timeout 3400 < /dev/null
$C exec -s nits4 --timeout 200 -f tools/_colab_zip_sens.py < /dev/null
$C download -s nits4 /content/sens_out.zip data/pose2/sens_out.zip < /dev/null
$C stop -s nits4 < /dev/null
echo PIPELINE_FINISHED
