#!/bin/bash
cd /d/NITS; export MSYS_NO_PATHCONV=1 PYTHONIOENCODING=utf-8; C="./tools/colabenv/Scripts/python.exe tools/colab.py"; S=ob2
cp -f data/pose2/own_best_r2yt.pt tools/own_best.pt
ready=0
for i in $(seq 1 60); do
  GPUFLAG="--gpu T4"; [ $i -gt 6 ] && GPUFLAG=""   # after 6 failed GPU attempts fall back to a Colab CPU runtime (still on Colab, not on the user's PC)
  if $C new $GPUFLAG -s $S < /dev/null 2>&1 | grep -q READY; then
    ok=1; for f in bt_3.zip own_best.pt; do up=0; for t in 1 2 3; do $C upload -s $S tools/$f /content/$f < /dev/null 2>&1 | grep -q Uploaded && { up=1; break; }; sleep 5; done; [ $up = 1 ] || { ok=0; break; }; done
    [ $ok = 1 ] && { ready=1; echo "GPU + uploads OK (attempt $i)"; break; }
    echo "attempt $i: upload failed"; $C stop -s $S < /dev/null > /dev/null 2>&1
  else echo "attempt $i: no GPU"; fi
  sleep 60
done
[ $ready = 1 ] || { echo NO_GPU; exit 1; }
printf 'import ultralytics\nprint("IMPORT_OK")\n' > tools/_c_chk6.py; iok=0
for t in 1 2 3; do $C install -s $S ultralytics opencv-python-headless < /dev/null > tools/colab_obv_install_$t.log 2>&1
  $C exec -s $S -f tools/_c_chk6.py --timeout 120 < /dev/null 2>&1 | grep -q IMPORT_OK && { iok=1; echo "deps OK"; break; }; done
[ $iok = 1 ] || { echo DEPS_FAILED; $C stop -s $S < /dev/null; exit 1; }
$C exec -s $S -f tools/colab_run_ownballvar.py --timeout 20000 < /dev/null > tools/colab_ownballvar_exec.log 2>&1
$C download -s $S /content/ownball_var_out.zip data/pose2/ownball_var_out.zip < /dev/null
$C stop -s $S < /dev/null
echo PIPELINE_FINISHED
