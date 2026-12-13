#!/usr/bin/env bash

date_str=$(date +"%A, %d %b")
weather=$(python3 -c '
import urllib.request
try:
    h = "wttr" + ".in"
    r = urllib.request.urlopen(f"https://{h}/Yekaterinburg?lang=ru&format=%t+%C", timeout=2)
    w = " ".join(r.read().decode("utf-8", errors="replace").split())
    print(w if w and "<" not in w else "—")
except Exception:
    print("—")
')

DATE_VAL="$date_str" WEATHER_VAL="$weather" python3 -c '
import os

W = 45

def row(art, key, val):
    content = f"{art:<18} {key:<7} {val}"
    padded = content[:W].ljust(W).replace("%", "%%")
    print(f"│{padded}│")

print("┌" + "─" * W + "┐")
row("       /\\", "USER:", "danil@archlinux")
row("      /  \\", "───────", "───────────────────")
row("     /\\   \\", "OS:", "Arch Linux x86_64")
row("    /      \\", "WM:", "Niri (Wayland)")
row("   /   ,,   \\", "SHELL:", "fish")
row("  /   |  |  -\\", "ДАТА:", os.environ["DATE_VAL"])
row(" /_-'\'''\''    '\'''\''-_\\", "ПОГОДА:", os.environ["WEATHER_VAL"])
print("└" + "─" * W + "┘")
'
