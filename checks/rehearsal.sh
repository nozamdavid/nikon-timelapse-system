#!/bin/sh
set -eu
python3 -m py_compile pi/capture.py pi/dashboard.py
NIKON_STAGE="${TMPDIR:-/tmp}/nikon-stage" NIKON_STATUS="${TMPDIR:-/tmp}/nikon-status.json" python3 - <<'PY'
import os
from pathlib import Path
import sys
sys.path.insert(0, 'pi')
import capture
Path(capture.STAGE).mkdir(parents=True, exist_ok=True)
print('rehearsal staging path:', capture.STAGE)
PY
echo 'rehearsal ok'
