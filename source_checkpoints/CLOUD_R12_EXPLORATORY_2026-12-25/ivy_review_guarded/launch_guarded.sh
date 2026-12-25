#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "$0")"
# Verify exact all seven outputs and log absent using lexists, including broken symlinks. No scene work precedes this.
python -B - <<'PY'
import os,sys
names=('IVY_REVIEW.blend','IVY_NORMAL.png','IVY_CLOSE.png','IVY_NORMAL.png.frame.json','IVY_CLOSE.png.frame.json','ACTUAL_IVY_SOURCE_READBACK.json','ACTUAL_IVY_RENDER_RECEIPT.json','render_review.log')
occupied=[n for n in names if os.path.lexists(n)]
if occupied:print('HOLD occupied',occupied);sys.exit(44)
PY
# The shell reserves log without clobbering (noclobber) then execs one Blender process.
set -o noclobber
export IVY_REVIEW_GUARDED=exact-frozen-r3-guarded-v1
exec blender -b --factory-startup -t 4 --python-exit-code 41 --python build_review_guarded.py >render_review.log 2>&1
