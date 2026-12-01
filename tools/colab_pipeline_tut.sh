#!/bin/bash
cd /d/NITS; export MSYS_NO_PATHCONV=1 PYTHONIOENCODING=utf-8; C="./tools/colabenv/Scripts/python.exe tools/colab.py"
ready=0
for i in $(seq 1 40); do
  if $C new --gpu T4 -s tut1 < /dev/null 2>&1 | grep -q READY; then
    ok=1
    for k in 0 1 2 3 4; do
      up=0; for t in 1 2 3; do $C upload -s tut1 tools/pt_$k.zip /content/pt_$k.zip < /dev/null 2>&1 | grep -q Uploaded && { up=1; break; }; sleep 5; done
      [ $up = 1 ] || { ok=0; break; }
    done
    if [ $ok = 1 ]; then ready=1; echo "GPU + uploads OK on attempt $i"; break; fi
    echo "attempt $i: upload failed, restarting"; $C stop -s tut1 < /dev/null > /dev/null 2>&1
  else echo "attempt $i: no GPU available"; fi
  sleep 60
done
[ $ready = 1 ] || { echo NO_GPU; exit 1; }
printf 'import rtmlib, onnxruntime, cv2, scipy, yaml
print("IMPORT_OK", onnxruntime.get_available_providers())
' > tools/_c_chk.py
iok=0
for t in 1 2 3; do
  $C install -s tut1 onnxruntime-gpu rtmlib opencv-python-headless scipy pyyaml < /dev/null > tools/colab_install_$t.log 2>&1
  $C exec -s tut1 -f tools/_c_chk.py --timeout 120 < /dev/null 2>&1 | grep -q IMPORT_OK && { iok=1; echo "deps OK (try $t)"; break; }
  echo "deps missing, retry $t"
done
[ $iok = 1 ] || { echo DEPS_FAILED; $C stop -s tut1 < /dev/null; exit 1; }
$C exec -s tut1 -f tools/colab_run_tutorials.py --timeout 3400 < /dev/null > tools/colab_tut_exec.log 2>&1
$C download -s tut1 /content/tout.zip data/pose2/tut_out.zip < /dev/null
$C stop -s tut1 < /dev/null
echo PIPELINE_FINISHED
