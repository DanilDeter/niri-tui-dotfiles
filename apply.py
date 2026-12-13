#!/usr/bin/env python3
import json, os, re, subprocess, tomllib

HOME = os.path.expanduser("~")
DOTS = f"{HOME}/dotfiles"
STATE_FILE = f"{DOTS}/.current_palette.json"

with open(f"{DOTS}/theme.toml", "rb") as f:
    cfg = tomllib.load(f)

new_p = cfg["palette"]
s = cfg["system"]

# Загружаем предыдущую палитру (или берём эталонную матричную при первом запуске)
DEFAULT_PALETTE = {
    "bg": "#0a0f0a",
    "bg_alt": "#0d140d",
    "border": "#2d5f2d",
    "hover_bg": "#1f4d1f",
    "fg": "#7fdf7f",
    "fg_bright": "#a5f0a5",
    "fg_dim": "#5fbf5f",
    "danger": "#ff4d4d",
    "danger_bg": "#2a0f0f",
}

if os.path.isfile(STATE_FILE):
    with open(STATE_FILE, "r", encoding="utf-8") as f:
        old_p = json.load(f)
else:
    old_p = DEFAULT_PALETTE

TARGET_FILES = [
    f"{DOTS}/config/waybar/style.css",
    f"{DOTS}/config/waybar/config.jsonc",
    f"{DOTS}/config/waybar/sysdash.py",
    f"{DOTS}/config/gtklock/style.css",
    f"{DOTS}/config/gtklock/sysinfo.sh",
    f"{DOTS}/config/gtklock/sysmon_live.py",
    f"{DOTS}/config/mako/config",
    f"{DOTS}/config/fuzzel/fuzzel.ini",
]

for path in TARGET_FILES:
    if not os.path.isfile(path):
        continue
    with open(path, "r", encoding="utf-8") as f:
        text = f.read()

    # Заменяем через временные плейсхолдеры, чтобы цвета не перезаписали друг друга
    for key, old_hex in old_p.items():
        if key in new_p:
            text = re.sub(re.escape(old_hex), f"__TOKEN_{key}__", text, flags=re.IGNORECASE)
    for key, new_hex in new_p.items():
        text = text.replace(f"__TOKEN_{key}__", new_hex)

    # Обновляем город погоды
    text = re.sub(r'(wttr\.in/)[A-Za-z_-]+', rf'\g<1>{s["city"]}', text)

    with open(path, "w", encoding="utf-8") as f:
        f.write(text)
    print(f"[OK] Обновлён: {os.path.relpath(path, DOTS)}")

with open(STATE_FILE, "w", encoding="utf-8") as f:
    json.dump(new_p, f, indent=2)

# Перезапуск активных компонентов
subprocess.run("killall waybar 2>/dev/null; nohup waybar >/dev/null 2>&1 &", shell=True)
subprocess.run("pkill -x mako 2>/dev/null; nohup mako >/dev/null 2>&1 &", shell=True)
print("\n[DONE] Палитра и настройки успешно применены!")
