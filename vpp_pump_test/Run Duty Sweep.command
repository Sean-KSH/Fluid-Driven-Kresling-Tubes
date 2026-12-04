#!/bin/bash
# Double-click to run one duty sweep: 0 to 100% in 10% steps, 5 s each.
# Saves the full log and a per-step summary in the logs folder.
cd "$(dirname "$0")"

PY=""
for c in /opt/anaconda3/bin/python3 "$HOME/anaconda3/bin/python3" "$HOME/opt/anaconda3/bin/python3" \
         /opt/miniconda3/bin/python3 "$HOME/miniconda3/bin/python3" \
         /opt/homebrew/bin/python3 /usr/local/bin/python3 /usr/bin/python3; do
  if [ -x "$c" ]; then PY="$c"; break; fi
done
if [ -z "$PY" ]; then PY="$(command -v python3)"; fi
if [ -z "$PY" ]; then
  echo "Could not find Python 3 on this Mac."
  read -n 1 -s -r -p "Press any key to close."
  exit 1
fi

"$PY" pump_logger.py --sweep 5 --quiet "$@"
echo
read -n 1 -s -r -p "Press any key to close this window."
