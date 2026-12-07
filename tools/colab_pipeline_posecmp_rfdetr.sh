#!/bin/bash
# Pose model comparison (RTMW wholebody, RF-DETR detector vs RTMPose-x Halpe26 baseline), ON COLAB ONLY.
cd /d/NITS; export MSYS_NO_PATHCONV=1 PYTHONIOENCODING=utf-8; C="./tools/colabenv/Scripts/python.exe tools/colab.py"; S=pc3
ready=0
for i in $(seq 1 60); do
  GPUFLAG="--gpu T4"; [ $i -gt 6 ] && GPUFLAG=""   # after 6 failed GPU attempts: Colab CPU runtime (still not the user's PC)
  if $C new $GPUFLAG -s $S < /dev/null 2>&1 | grep -q READY; then
    up=0; for t in 1 2 3; do $C upload -s $S tools/payload_posecmp.zip /content/payload.zip < /dev/null 2>&1 | grep -q Uploaded && { up=1; break; }; sleep 5; done
    [ $up = 1 ] && { ready=1; echo "session + upload OK (attempt $i, gpu flag: '$GPUFLAG')"; break; }
    echo "attempt $i: upload failed"; $C stop -s $S < /dev/null > /dev/null 2>&1
  else echo "attempt $i: no session"; fi
  sleep 60
done
[ $ready = 1 ] || { echo NO_SESSION; exit 1; }
printf 'import rtmlib, onnxruntime, cv2, scipy, yaml\nprint("IMPORT_OK")\n' > tools/_c_chk7.py; iok=0
for t in 1 2 3; do $C install -s $S onnxruntime-gpu rtmlib opencv-python-headless scipy pyyaml rfdetr < /dev/null > tools/colab_pc2_install_$t.log 2>&1
  $C exec -s $S -f tools/_c_chk7.py --timeout 180 < /dev/null 2>&1 | grep -q IMPORT_OK && { iok=1; echo "deps OK"; break; }; done
[ $iok = 1 ] || { echo DEPS_FAILED; $C stop -s $S < /dev/null; exit 1; }
$C upload -s $S tools/colab_run_posecmp.py /content/colab_run_posecmp.py < /dev/null
$C exec -s $S -f tools/colab_run_posecmp_rfdetr.py --timeout 20000 < /dev/null > tools/colab_posecmp_rfdetr_exec.log 2>&1
$C download -s $S /content/posecmp_out.zip data/posecmp_rfdetr_out.zip < /dev/null
$C stop -s $S < /dev/null
echo PIPELINE_FINISHED
