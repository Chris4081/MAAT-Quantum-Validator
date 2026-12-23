#!/bin/bash
set -e
cd "$(dirname "$0")"
export PATH="/Library/Frameworks/Python.framework/Versions/3.11/bin:/opt/homebrew/bin:/usr/local/bin:$PATH"
export OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1
if [ ! -x .venv/bin/python ]; then
  python3 -c 'import sys; assert sys.version_info >= (3,11), "Please install Python 3.11 or newer."'
  python3 -m venv .venv
fi
if ! .venv/bin/python -c 'import numpy,scipy,fastapi,uvicorn,sympy,reportlab' 2>/dev/null; then
  .venv/bin/python -m pip install -r requirements.txt
fi
exec .venv/bin/python -m backend.app
