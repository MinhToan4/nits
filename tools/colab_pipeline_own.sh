#!/bin/bash
cd /d/NITS; export MSYS_NO_PATHCONV=1 PYTHONIOENCODING=utf-8; C="./tools/colabenv/Scripts/python.exe tools/colab.py"; S=own1
ready=0
for i in $(seq 1 60); do
  if $C new --gpu T4 -s $S < /dev/null 2>&1 | grep -q READY; then
    ok=1
    for f in bt_0.zip bt_1.zip bt_2.zip own_ball.zip bt_best.onnx; do up=0; for t in 1 2 3; do $C upload -s $S tools/$f /content/$f < /dev/null 2>&1 | grep -q Uploaded && { up=1; break; }; sleep 5; done; [ $up = 1 ] || { ok=0; break; }; done
    [ $ok = 1 ] && { ready=1; echo "GPU + uploads OK (attempt $i)"; break; }
    echo "attempt $i: upload failed"; $C stop -s $S < /dev/null > /dev/null 2>&1
  else echo "attempt $i: no GPU"; fi
  sleep 60
done
[ $ready = 1 ] || { echo NO_GPU; exit 1; }
printf 'import ultralytics, onnx\nprint("IMPORT_OK")\n' > tools/_c_chk3.py; iok=0
for t in 1 2 3; do $C install -s $S ultralytics onnx onnxslim onnxruntime opencv-python-headless < /dev/null > tools/colab_own_install_$t.log 2>&1
  $C exec -s $S -f tools/_c_chk3.py --timeout 120 < /dev/null 2>&1 | grep -q IMPORT_OK && { iok=1; echo "deps OK"; break; }; done
[ $iok = 1 ] || { echo DEPS_FAILED; $C stop -s $S < /dev/null; exit 1; }
$C exec -s $S -f tools/colab_train_own.py --timeout 14000 < /dev/null > tools/colab_own_exec.log 2>&1
for f in own_results.json own_best.onnx own_best.pt; do $C download -s $S /content/$f data/pose2/$f < /dev/null; done
$C stop -s $S < /dev/null
echo PIPELINE_FINISHED
