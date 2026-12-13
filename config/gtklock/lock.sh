#!/usr/bin/env bash

python3 /home/danil/.config/gtklock/sysmon_live.py &
MON_PID=$!
trap "kill $MON_PID 2>/dev/null" EXIT

# Даём Python 0.3 сек зарегистрироваться в D-Bus до старта gtklock
sleep 0.3

FETCH=$(/home/danil/.config/gtklock/sysinfo.sh)

gtklock \
  -c /home/danil/.config/gtklock/config.ini \
  -s /home/danil/.config/gtklock/style.css \
  -b /home/danil/.config/gtklock/black.png \
  --date-format "${FETCH}"
