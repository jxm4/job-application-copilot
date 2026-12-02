#!/bin/sh
# One-time setup: Python venv + pinned packages.
set -e
cd "$(dirname "$0")"
command -v python3 >/dev/null || { echo "Python 3.10+ not found. Install it and run this again."; exit 1; }
[ -x venv/bin/python ] || python3 -m venv venv
venv/bin/python -m pip install -q -r requirements.txt
echo "Setup done. Run ./jobs.sh to search for jobs."
