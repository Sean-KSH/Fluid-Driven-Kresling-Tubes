#!/bin/bash
# Double-click to start the pump logger. Plug the Arduino in first.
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

echo "Using $PY"
"$PY" pump_logger.py "$@"
echo
read -n 1 -s -r -p "Press any key to close this window."
