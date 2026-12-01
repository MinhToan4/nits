#!/bin/bash
# Round-2 ball training: variant A (product-safe: own clips only) then variant B (+ YouTube-derived frames, research only).
cd /d/NITS; export MSYS_NO_PATHCONV=1 PYTHONIOENCODING=utf-8; C="./tools/colabenv/Scripts/python.exe tools/colab.py"
run_variant () {  # $1 = tag, $2 = use_yt (0/1), $3 = session
  local TAG=$1 YT=$2 S=$3 ready=0
  local FILES="bt_0.zip bt_1.zip bt_2.zip own_ball.zip bt_best.onnx"; [ "$YT" = 1 ] && FILES="$FILES own_ball_yt.zip"
  for i in $(seq 1 60); do
    if $C new --gpu T4 -s $S < /dev/null 2>&1 | grep -q READY; then
      ok=1; for f in $FILES; do up=0; for t in 1 2 3; do $C upload -s $S tools/$f /content/$f < /dev/null 2>&1 | grep -q Uploaded && { up=1; break; }; sleep 5; done; [ $up = 1 ] || { ok=0; break; }; done
      if [ $ok = 1 ]; then $C upload -s $S tools/own_best_r1.pt /content/own_best_r1.pt < /dev/null 2>&1 | grep -q Uploaded; ready=1; echo "[$TAG] GPU + uploads OK (attempt $i)"; break; fi
      echo "[$TAG] attempt $i: upload failed"; $C stop -s $S < /dev/null > /dev/null 2>&1
    else echo "[$TAG] attempt $i: no GPU"; fi
    sleep 60
  done
  [ $ready = 1 ] || { echo "[$TAG] NO_GPU"; return 1; }
  printf 'import ultralytics, onnx\nprint("IMPORT_OK")\n' > tools/_c_chk5.py; local iok=0
  for t in 1 2 3; do $C install -s $S ultralytics onnx onnxslim onnxruntime opencv-python-headless < /dev/null > tools/colab_r2_${TAG}_install_$t.log 2>&1
    $C exec -s $S -f tools/_c_chk5.py --timeout 120 < /dev/null 2>&1 | grep -q IMPORT_OK && { iok=1; echo "[$TAG] deps OK"; break; }; done
  [ $iok = 1 ] || { echo "[$TAG] DEPS_FAILED"; $C stop -s $S < /dev/null; return 1; }
  $C exec -s $S -f tools/colab_train_own.py --env TAG=$TAG --env USE_YT=$YT --env EPOCHS=50 --timeout 14000 < /dev/null > tools/colab_r2_${TAG}_exec.log 2>&1
  for f in own_results_$TAG.json own_best_$TAG.onnx own_best_$TAG.pt; do $C download -s $S /content/$f data/pose2/$f < /dev/null; done
  $C stop -s $S < /dev/null; echo "[$TAG] FINISHED"
}
run_variant r2own 0 r2a
run_variant r2yt 1 r2b
echo PIPELINE_FINISHED
