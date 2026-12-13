#!/usr/bin/env bash

items=$(makoctl history 2>/dev/null | python3 -c '
import sys, re
text = sys.stdin.read()
blocks = re.split(r"(?=^Notification \d+:)", text, flags=re.M)
out = []
for b in blocks:
    b = b.strip()
    if not b:
        continue
    m_id = re.match(r"Notification (\d+):\s*(.*)", b)
    if not m_id:
        continue
    nid, summary = m_id.group(1), m_id.group(2).strip()
    m_app = re.search(r"App name:\s*(.*)", b)
    app = m_app.group(1).strip() if m_app else ""
    body_lines = [
        line.strip() for line in b.splitlines()[1:]
        if not re.match(r"^\s*(App name|Urgency|Actions|Category|Desktop entry):", line) and line.strip()
    ]
    body = " ".join(body_lines)
    prefix = f"[{app}] " if app else ""
    text_part = f"{summary}: {body}" if body else summary
    tag = f"#{nid}"
    out.append(f"{tag:<4} │ {prefix}{text_part}")
print("\n".join(out))
')

if [ -z "$items" ]; then
    echo "Нет пропущенных уведомлений" | fuzzel --dmenu --prompt="NTF > " --lines=1 --width=36 >/dev/null
    exit 0
fi

menu="Очистить всю историю\n${items}"
chosen=$(echo -e "$menu" | fuzzel --dmenu --prompt="NTF > " --lines=8 --width=55)

if [[ "$chosen" == *"Очистить всю историю"* ]]; then
    pkill -x mako && nohup mako >/dev/null 2>&1 &
elif [[ "$chosen" =~ ^#([0-9]+) ]]; then
    makoctl restore -n "${BASH_REMATCH[1]}"
fi

