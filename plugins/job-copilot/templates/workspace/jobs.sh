#!/bin/sh
# ./jobs.sh = search and open the CSV.   ./jobs.sh auto = unattended, nothing opened.
cd "$(dirname "$0")" || exit 1
[ -x venv/bin/python ] || { echo "venv missing - run ./setup_env.sh once."; exit 1; }
if [ "$1" = auto ]; then exec venv/bin/python jobs.py --auto; else exec venv/bin/python jobs.py; fi
