#!/bin/bash
# GPU benchmark of the pipeline, ON COLAB ONLY. Results: data/pose2/e2e_out.json
cd /d/NITS; export MSYS_NO_PATHCONV=1 PYTHONIOENCODING=utf-8; C="./tools/colabenv/Scripts/python.exe tools/colab.py"; S=e2e1
ready=0
for i in $(seq 1 60); do
  if $C new --gpu T4 -s $S < /dev/null 2>&1 | grep -q READY; then
    ok=1
    for pair in "tools/payload_e2e.zip:/content/payload.zip" "models/ball/own_best.onnx:/content/own_best.onnx"; do
      src=${pair%%:*}; dst=${pair##*:}; up=0
      for t in 1 2 3; do $C upload -s $S $src $dst < /dev/null 2>&1 | grep -q Uploaded && { up=1; break; }; sleep 5; done
      [ $up = 1 ] || { ok=0; break; }
    done
    [ $ok = 1 ] && { ready=1; echo "GPU session + uploads OK (attempt $i)"; break; }
    echo "attempt $i: upload failed"; $C stop -s $S < /dev/null > /dev/null 2>&1
  else echo "attempt $i: no GPU"; fi
  sleep 60
done
[ $ready = 1 ] || { echo NO_GPU; exit 1; }
printf 'import rtmlib, onnxruntime, cv2, scipy, yaml\nprint("IMPORT_OK")\n' > tools/_c_chk12.py; iok=0
for t in 1 2 3; do $C install -s $S onnxruntime-gpu rtmlib opencv-python-headless scipy pyyaml fastapi python-multipart httpx < /dev/null > tools/colab_e2e_install_$t.log 2>&1
  $C exec -s $S -f tools/_c_chk12.py --timeout 180 < /dev/null 2>&1 | grep -q IMPORT_OK && { iok=1; echo "deps OK"; break; }; done
[ $iok = 1 ] || { echo DEPS_FAILED; $C stop -s $S < /dev/null; exit 1; }
$C exec -s $S -f tools/colab_run_e2e.py --timeout 3000 < /dev/null > tools/colab_e2e_exec.log 2>&1
$C download -s $S /content/e2e_out.json data/pose2/e2e_out.json < /dev/null
$C stop -s $S < /dev/null
echo PIPELINE_FINISHED
