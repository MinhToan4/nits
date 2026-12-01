#!/bin/bash
cd /d/NITS; export MSYS_NO_PATHCONV=1 PYTHONIOENCODING=utf-8; C="./tools/colabenv/Scripts/python.exe tools/colab.py"; S=bt1
ready=0
for i in $(seq 1 60); do
  if $C new --gpu T4 -s $S < /dev/null 2>&1 | grep -q READY; then
    ok=1; for k in 0 1 2 3; do up=0; for t in 1 2 3; do $C upload -s $S tools/bt_$k.zip /content/bt_$k.zip < /dev/null 2>&1 | grep -q Uploaded && { up=1; break; }; sleep 5; done; [ $up = 1 ] || { ok=0; break; }; done
    [ $ok = 1 ] && { ready=1; echo "GPU + uploads OK (attempt $i)"; break; }
    echo "attempt $i: upload failed"; $C stop -s $S < /dev/null > /dev/null 2>&1
  else echo "attempt $i: no GPU"; fi
  sleep 60
done
[ $ready = 1 ] || { echo NO_GPU; exit 1; }
iok=0; for t in 1 2 3; do
  $C install -s $S ultralytics onnx onnxslim opencv-python-headless PyYAML < /dev/null > tools/colab_bt_install_$t.log 2>&1
  printf 'import ultralytics, onnx\nprint("IMPORT_OK", ultralytics.__version__)\n' > tools/_c_chk2.py
  $C exec -s $S -f tools/_c_chk2.py --timeout 120 < /dev/null 2>&1 | grep -q IMPORT_OK && { iok=1; echo "deps OK"; break; }; done
[ $iok = 1 ] || { echo DEPS_FAILED; $C stop -s $S < /dev/null; exit 1; }
$C exec -s $S -f tools/colab_run_balltrain.py --timeout 14000 < /dev/null > tools/colab_balltrain_exec.log 2>&1
for f in best.onnx small_artifacts.zip; do $C download -s $S /content/ball_training/$f data/pose2/bt_$f < /dev/null; done
$C download -s $S /content/ball_training_results.zip data/pose2/bt_results.zip < /dev/null
$C stop -s $S < /dev/null
echo PIPELINE_FINISHED
