#!/usr/bin/env python3
import json, os, re, subprocess, tomllib

HOME = os.path.expanduser("~")
DOTS = f"{HOME}/dotfiles"

with open(f"{DOTS}/theme.toml", "rb") as f:
    cfg = tomllib.load(f)

p = cfg["palette"]
s = cfg["system"]
op = s.get("opacity", "ee")

# Вспомогательная функция: "#0a0f0a" -> "0a0f0aee" (для fuzzel)
def hex_no_hash(h, alpha=""):
    return h.lstrip("#").lower() + alpha

# 1. Генерируем конфиг Mako (учитываем альфа-канал)
mako_cfg = f"{DOTS}/config/mako/config"
os.makedirs(os.path.dirname(mako_cfg), exist_ok=True)
with open(mako_cfg, "w", encoding="utf-8") as f:
    f.write(f"""font={s['font']} 11
width=360
height=140
margin=16
padding=14
border-size=1
border-radius=0
icons=1
max-icon-size=36
default-timeout=5000

background-color={p['bg']}{op}
text-color={p['fg']}
border-color={p['border']}
progress-color=over {p['hover_bg']}

format=<b>%s</b>\\n%b

[urgency=low]
border-color={p['hover_bg']}
text-color={p['fg_dim']}
default-timeout=3000

[urgency=normal]
border-color={p['border']}
text-color={p['fg']}

[urgency=critical]
background-color={p['danger_bg']}{op}
border-color={p['danger']}
text-color={p['danger']}
default-timeout=0
""")

# 2. Генерируем конфиг Fuzzel (цвета в формате RRGGBBAA без решётки)
fuzzel_cfg = f"{DOTS}/config/fuzzel/fuzzel.ini"
os.makedirs(os.path.dirname(fuzzel_cfg), exist_ok=True)
with open(fuzzel_cfg, "w", encoding="utf-8") as f:
    f.write(f"""[main]
font={s['font']}:size=12
prompt="> "
terminal=kitty
layer=overlay
width=38
lines=10
horizontal-pad=18
vertical-pad=14
inner-pad=8

[colors]
background={hex_no_hash(p['bg'], op)}
text={hex_no_hash(p['fg'], 'ff')}
prompt={hex_no_hash(p['fg_bright'], 'ff')}
input={hex_no_hash(p['fg_bright'], 'ff')}
match={hex_no_hash(p['fg_bright'], 'ff')}
selection={hex_no_hash(p['hover_bg'], 'ff')}
selection-text={hex_no_hash(p['fg_bright'], 'ff')}
selection-match={hex_no_hash(p['fg_bright'], 'ff')}
border={hex_no_hash(p['border'], 'ff')}

[border]
width=1
radius=0
""")

# 3. Генерируем Waybar style.css напрямую из палитры
wb_css = f"{DOTS}/config/waybar/style.css"
if os.path.isfile(wb_css):
    with open(wb_css, "w", encoding="utf-8") as f:
        f.write(f"""* {{
  font-family: "{s['font']}", monospace;
  font-size: 12px;
  font-weight: bold;
  border-radius: 0px;
  min-height: 0;
}}

window#waybar {{
  background-color: {p['bg']};
  border-bottom: 1px solid {p['border']};
  color: {p['fg']};
}}

#workspaces button {{
  padding: 0 8px;
  color: {p['fg_dim']};
  background-color: transparent;
  border: 1px solid transparent;
}}

#workspaces button.active {{
  color: {p['bg']};
  background-color: {p['fg']};
}}

#workspaces button:hover {{
  border-color: {p['border']};
  color: {p['fg_bright']};
}}

#pulseaudio,
#network,
#cpu,
#custom-gpu,
#memory,
#custom-language,
#clock,
#custom-weather,
#tray,
#custom-notif,
#custom-power {{
  padding: 2px 8px;
  color: {p['fg']};
  background-color: {p['bg_alt']};
  border: 1px solid {p['border']};
}}

#pulseaudio:hover,
#network:hover,
#cpu:hover,
#custom-gpu:hover,
#memory:hover,
widget > box:hover > #custom-gpu,
widget > box:hover > #custom-language,
widget > box:hover > #custom-notif {{
  background-color: {p['hover_bg']};
  border-color: {p['fg']};
  color: {p['fg_bright']};
}}

widget > box:hover > #custom-power,
#custom-power:hover {{
  background-color: {p['danger_bg']};
  border-color: {p['danger']};
  color: {p['danger']};
}}

#pulseaudio.muted,
#network.disconnected {{
  color: {p['danger']};
  border-color: {p['danger']};
}}

tooltip {{
  background-color: {p['bg']};
  border: 1px solid {p['fg']};
  color: {p['fg']};
}}

tooltip label {{
  color: {p['fg']};
}}
""")

# 4. Обновляем Kitty (перекрашиваем всю 16-цветную палитру терминала)
kitty_dir = f"{DOTS}/config/kitty"
if os.path.isdir(kitty_dir):
    with open(f"{kitty_dir}/current-theme.conf", "w", encoding="utf-8") as f:
        f.write(f"""background {p['bg']}
foreground {p['fg']}
cursor {p['fg_bright']}
selection_background {p['hover_bg']}
selection_foreground {p['fg_bright']}

color0  {p['bg']}
color8  {p['border']}
color1  {p['danger']}
color9  {p['danger']}
color2  {p['fg']}
color10 {p['fg_bright']}
color3  {p['fg_bright']}
color11 {p['fg_bright']}
color4  {p['fg_dim']}
color12 {p['fg']}
color5  {p['fg']}
color13 {p['fg_bright']}
color6  {p['fg_bright']}
color14 {p['fg_bright']}
color7  {p['fg']}
color15 {p['fg_bright']}
""")
    kitty_main = f"{kitty_dir}/kitty.conf"
    if os.path.isfile(kitty_main):
        with open(kitty_main, "r", encoding="utf-8") as f:
            k_text = f.read()
        if "include current-theme.conf" not in k_text:
            with open(kitty_main, "a", encoding="utf-8") as f:
                f.write("\ninclude current-theme.conf\n")
    subprocess.run(["killall", "-SIGUSR1", "kitty"], stderr=subprocess.DEVNULL)

# 5. Обновляем Niri (рамку активного окна) и Calinator
niri_cfg = f"{DOTS}/config/niri/config.kdl"
if os.path.isfile(niri_cfg):
    with open(niri_cfg, "r", encoding="utf-8") as f:
        n_text = f.read()
    n_text = re.sub(r'(active-color\s+")#[0-9a-fA-F]{6}(")', rf'\g<1>{p["fg"]}\g<2>', n_text)
    with open(niri_cfg, "w", encoding="utf-8") as f:
        f.write(n_text)

cal_cfg = f"{DOTS}/config/calinator/config.toml"
cal_theme = s.get("calinator_theme", "")
if cal_theme and os.path.isfile(cal_cfg):
    with open(cal_cfg, "r", encoding="utf-8") as f:
        c_text = f.read()
    c_text = re.sub(r'^theme\s*=\s*"[^"]*"', f'theme = "{cal_theme}"', c_text, flags=re.M)
    with open(cal_cfg, "w", encoding="utf-8") as f:
        f.write(c_text)

# 6. Обновляем город в sysinfo.sh / sysmon_live.py и цвета в sysdash.py / gtklock
for script_path in [f"{DOTS}/config/gtklock/sysinfo.sh", f"{DOTS}/config/gtklock/sysmon_live.py"]:
    if os.path.isfile(script_path):
        with open(script_path, "r", encoding="utf-8") as f:
            st = f.read()
        st = re.sub(r'(wttr\.in/)[A-Za-z_-]+', rf'\g<1>{s["city"]}', st)
        with open(script_path, "w", encoding="utf-8") as f:
            f.write(st)

# Перезапуск Waybar и Mako
subprocess.run("killall waybar 2>/dev/null; nohup waybar >/dev/null 2>&1 &", shell=True)
subprocess.run("pkill -x mako 2>/dev/null; nohup mako >/dev/null 2>&1 &", shell=True)

# 7. Генерируем gtklock/style.css из активной палитры
gtk_css = f"{DOTS}/config/gtklock/style.css"
if os.path.isdir(os.path.dirname(gtk_css)):
    with open(gtk_css, "w", encoding="utf-8") as f:
        f.write(f"""* {{
  font-family: "{s['font']}", monospace;
  color: {p['fg']};
  border-radius: 0px;
  box-shadow: none;
  text-shadow: none;
}}

#window-box {{
  background-color: {p['bg']};
  border: 1px solid {p['border']};
  padding: 28px 36px;
}}

#clock-label {{
  font-size: 36px;
  font-weight: bold;
  color: {p['fg']};
}}

#date-label {{
  font-family: "{s['font']}", monospace;
  font-size: 13px;
  color: {p['fg']};
  background-color: transparent;
  border: none;
  padding: 6px 0px;
  margin-top: 8px;
  margin-bottom: 14px;
}}

#user-image {{
  opacity: 0;
  min-width: 0px;
  min-height: 0px;
  margin: 0px;
  padding: 0px;
}}

#user-name {{
  font-size: 14px;
  color: {p['fg_bright']};
  margin-bottom: 10px;
}}

#input-label,
#window-box button {{
  font-size: 0px;
  opacity: 0;
  min-width: 0px;
  min-height: 0px;
  margin: 0px;
  padding: 0px;
  border: none;
}}

entry,
entry:focus,
entry:backdrop {{
  background-color: {p['bg_alt']};
  background-image: none;
  color: {p['fg_bright']};
  border: 1px solid {p['border']};
  padding: 8px 14px;
  min-width: 381px;
  margin-left: -2px;
  margin-top: 4px;
}}

entry:focus {{
  border-color: {p['fg']};
}}

button,
button:backdrop {{
  background-color: {p['bg_alt']};
  background-image: none;
  color: {p['fg']};
  border: 1px solid {p['border']};
  padding: 4px 12px;
}}

button:hover {{
  background-color: {p['hover_bg']};
  border-color: {p['fg']};
}}

#error-label {{
  color: {p['danger']};
}}

#playerctl-box,
box#playerctl-box {{
  background-color: {p['bg_alt']};
  border: 1px solid {p['border']};
  padding: 12px 20px;
  margin-top: 24px;
}}

#playerctl-box label {{
  font-size: 15px;
  color: {p['fg']};
}}

#playerctl-box image {{
  opacity: 1;
  min-width: 32px;
  min-height: 32px;
  margin-right: 12px;
}}

#powerbar-box button {{
  background-color: {p['bg_alt']};
  background-image: none;
  border: 1px solid {p['border']};
  margin: 4px;
}}
""")

# 8. Обновляем календарь и nmtui в waybar/config.jsonc
wb_cfg = f"{DOTS}/config/waybar/config.jsonc"
if os.path.isfile(wb_cfg):
    with open(wb_cfg, "r", encoding="utf-8") as f:
        w_text = f.read()
    c_newt = p.get("newt", "green")
    newt_str = f"root={c_newt},black;window={c_newt},black;border=black,black;shadow=black,black;title={c_newt},black;button={c_newt},black;actbutton=black,{c_newt};listbox={c_newt},black;actlistbox=black,{c_newt};actsellistbox=black,{c_newt};textbox={c_newt},black;acttextbox={c_newt},black;entry={c_newt},black;label={c_newt},black;checkbox={c_newt},black;actcheckbox=black,{c_newt}"
    w_text = re.sub(r"NEWT_COLORS='[^']*'", f"NEWT_COLORS='{newt_str}'", w_text)
    w_text = re.sub(r'("months":\s*"<span color=\')#[0-9a-fA-F]{6}(\'>)', rf"\g<1>{p['fg_bright']}\g<2>", w_text)
    w_text = re.sub(r'("days":\s*"<span color=\')#[0-9a-fA-F]{6}(\'>)', rf"\g<1>{p['fg']}\g<2>", w_text)
    w_text = re.sub(r'("weeks":\s*"<span color=\')#[0-9a-fA-F]{6}(\'>)', rf"\g<1>{p['fg_dim']}\g<2>", w_text)
    w_text = re.sub(r'("weekdays":\s*"<span color=\')#[0-9a-fA-F]{6}(\'>)', rf"\g<1>{p['fg_dim']}\g<2>", w_text)
    w_text = re.sub(r'("today":\s*"<span background=\')#[0-9a-fA-F]{6}(\' color=\')#[0-9a-fA-F]{6}(\'>)', rf"\g<1>{p['fg']}\g<2>{p['bg']}\g<3>", w_text)
    with open(wb_cfg, "w", encoding="utf-8") as f:
        f.write(w_text)

# Перезапуск Waybar после обновления config.jsonc
subprocess.run("killall waybar 2>/dev/null; nohup waybar >/dev/null 2>&1 &", shell=True)

# 9. Генерируем тему Yazi (theme.toml) из активной палитры
yazi_theme = f"{DOTS}/config/yazi/theme.toml"
if os.path.isdir(os.path.dirname(yazi_theme)):
    with open(yazi_theme, "w", encoding="utf-8") as f:
        f.write(f"""[manager]
cwd = {{ fg = "{p['fg_bright']}", bold = true }}
hovered = {{ fg = "{p['bg']}", bg = "{p['fg']}", bold = true }}
preview_hovered = {{ underline = true }}
find_keyword = {{ fg = "{p['fg_bright']}", bold = true, italic = true }}
find_position = {{ fg = "{p['fg_dim']}", bg = "reset", italic = true }}
marker_copied = {{ fg = "{p['fg_bright']}", bg = "{p['hover_bg']}" }}
marker_cut = {{ fg = "{p['danger']}", bg = "{p['danger_bg']}" }}
marker_marked = {{ fg = "{p['fg']}", bg = "{p['hover_bg']}" }}
marker_selected = {{ fg = "{p['fg_bright']}", bg = "{p['hover_bg']}" }}
tab_active = {{ fg = "{p['bg']}", bg = "{p['fg']}", bold = true }}
tab_inactive = {{ fg = "{p['fg_dim']}", bg = "{p['bg_alt']}" }}
border_symbol = "│"
border_style = {{ fg = "{p['border']}" }}

[status]
separator_open = ""
separator_close = ""
separator_style = {{ fg = "{p['border']}", bg = "{p['bg_alt']}" }}
mode_normal = {{ fg = "{p['bg']}", bg = "{p['fg']}", bold = true }}
mode_select = {{ fg = "{p['bg']}", bg = "{p['fg_bright']}", bold = true }}
mode_unset = {{ fg = "{p['bg']}", bg = "{p['danger']}", bold = true }}
progress_label = {{ fg = "{p['fg_bright']}", bold = true }}
progress_normal = {{ fg = "{p['fg']}", bg = "{p['bg_alt']}" }}
progress_error = {{ fg = "{p['danger']}", bg = "{p['danger_bg']}" }}
permissions_t = {{ fg = "{p['fg']}" }}
permissions_r = {{ fg = "{p['fg_bright']}" }}
permissions_w = {{ fg = "{p['danger']}" }}
permissions_x = {{ fg = "{p['fg_dim']}" }}
permissions_s = {{ fg = "{p['border']}" }}

[input]
border = {{ fg = "{p['fg']}" }}
title = {{ fg = "{p['fg_bright']}" }}
value = {{ fg = "{p['fg']}" }}
selected = {{ reversed = true }}

[select]
border = {{ fg = "{p['border']}" }}
active = {{ fg = "{p['bg']}", bg = "{p['fg']}", bold = true }}
inactive = {{ fg = "{p['fg']}" }}

[which]
mask = {{ bg = "{p['bg']}" }}
cand = {{ fg = "{p['fg_bright']}" }}
rest = {{ fg = "{p['fg_dim']}" }}
desc = {{ fg = "{p['fg']}" }}
separator = "  "
separator_style = {{ fg = "{p['border']}" }}
""")

# 10. Перекраска Tide в Fish (включая иконку дома)
fg_c = p["fg"].lstrip("#")
fg_b = p["fg_bright"].lstrip("#")
tide_safe = (
    f"set -U tide_character_color {fg_c}; "
    f"set -U tide_git_color {fg_c}; "
    f"set -U tide_pwd_color_home {fg_c}; "
    f"set -U tide_pwd_color_anchors {fg_b}; "
    f"set -U tide_pwd_color_dirs {fg_c}; "
    f"set -U tide_pwd_color_truncated_dirs {fg_c}; "
    f"set -U tide_git_color_branch {fg_c}; "
    f"set -U tide_time_color {fg_c}; "
    f"set -U tide_status_color {fg_c}; "
    f"set -U tide_node_color {fg_c}; "
    f"set -U tide_python_color {fg_c}; "
    f"set -U tide_os_color {fg_c}"
)
subprocess.run(["fish", "-c", tide_safe], stderr=subprocess.DEVNULL)

# 11. Перекрашиваем живые обои asciieye и запускаем только если wallpaper_enabled == True
eye_json = f"{DOTS}/extras/asciieye/wlp-ng/project.json"
eye_script = f"{DOTS}/extras/asciieye/asciieye_bg.py"

def hex_to_norm_rgb(h):
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16) / 255.0, int(h[2:4], 16) / 255.0, int(h[4:6], 16) / 255.0
    return f"{r:.3f} {g:.3f} {b:.3f}"

if os.path.isfile(eye_json):
    with open(eye_json, "r", encoding="utf-8") as f:
        edata = json.load(f)
    props = edata.get("general", {}).get("properties", {})
    if "bgcolor" in props:   props["bgcolor"]["value"] = hex_to_norm_rgb(p["bg"])
    if "envcolor" in props:  props["envcolor"]["value"] = hex_to_norm_rgb(p["fg"])
    if "iriscolor" in props: props["iriscolor"]["value"] = hex_to_norm_rgb(p["fg"])
    if "veincolor" in props: props["veincolor"]["value"] = hex_to_norm_rgb(p["border"])
    if "patcolor" in props:  props["patcolor"]["value"] = hex_to_norm_rgb(p["fg_bright"])
    if "sealcolor" in props: props["sealcolor"]["value"] = hex_to_norm_rgb(p["fg"])

    with open(eye_json, "w", encoding="utf-8") as f:
        json.dump(edata, f, indent=2)

subprocess.run(["pkill", "-f", "asciieye_bg.py"], stderr=subprocess.DEVNULL)
if s.get("wallpaper_enabled", True) and os.path.isfile(eye_script):
    subprocess.Popen([
        "niri", "msg", "action", "spawn", "--",
        "env", "LD_PRELOAD=/usr/lib/libgtk4-layer-shell.so", "python", eye_script
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

# 12. Генерируем тему для системных окон GTK3 и GTK4 / Libadwaita (портал демки экрана, выбор файлов)
gtk_theme_css = f"""@define-color window_bg_color {p['bg']};
@define-color window_fg_color {p['fg']};
@define-color view_bg_color {p['bg_alt']};
@define-color view_fg_color {p['fg']};
@define-color headerbar_bg_color {p['bg_alt']};
@define-color headerbar_fg_color {p['fg_bright']};
@define-color card_bg_color {p['bg_alt']};
@define-color card_fg_color {p['fg']};
@define-color dialog_bg_color {p['bg']};
@define-color dialog_fg_color {p['fg']};
@define-color popover_bg_color {p['bg_alt']};
@define-color popover_fg_color {p['fg']};
@define-color accent_bg_color {p['hover_bg']};
@define-color accent_fg_color {p['fg_bright']};
@define-color accent_color {p['fg']};

window, dialog, messagedialog {{
  background-color: {p['bg']};
  color: {p['fg']};
  border: 1px solid {p['border']};
  border-radius: 0px;
}}

headerbar {{
  background-color: {p['bg_alt']};
  color: {p['fg_bright']};
  border-bottom: 1px solid {p['border']};
  box-shadow: none;
}}

button {{
  background-color: {p['bg_alt']};
  background-image: none;
  color: {p['fg']};
  border: 1px solid {p['border']};
  border-radius: 0px;
  box-shadow: none;
}}

button:hover, button:checked, button.suggested-action {{
  background-color: {p['hover_bg']};
  color: {p['fg_bright']};
  border-color: {p['fg']};
}}

list, row, frame, .card, scrolledwindow {{
  background-color: {p['bg_alt']};
  color: {p['fg']};
  border-color: {p['border']};
  border-radius: 0px;
}}

row:selected, row:hover {{
  background-color: {p['hover_bg']};
  color: {p['fg_bright']};
}}
"""

for ver in ("gtk-3.0", "gtk-4.0"):
    g_file = f"{DOTS}/config/{ver}/gtk.css"
    os.makedirs(os.path.dirname(g_file), exist_ok=True)
    with open(g_file, "w", encoding="utf-8") as f:
        f.write(gtk_theme_css)

# Перезапускаем портал GNOME, чтобы окно выбора экрана перечитало новый gtk.css
subprocess.run(["systemctl", "--user", "restart", "xdg-desktop-portal-gnome"], stderr=subprocess.DEVNULL)

# 13. Генерируем палитру для Qt5 и Qt6 приложений (Cura, VLC, OBS и др.)
qt_palette = f"""[ColorScheme]
active_colors={p['fg']}, {p['bg_alt']}, {p['border']}, {p['border']}, {p['bg']}, {p['border']}, {p['fg']}, {p['fg_bright']}, {p['fg']}, {p['bg']}, {p['bg']}, {p['bg']}, {p['hover_bg']}, {p['fg_bright']}, {p['fg']}, {p['danger']}, {p['bg_alt']}, {p['fg']}, {p['bg_alt']}, {p['fg']}, {p['fg_dim']}
disabled_colors={p['fg_dim']}, {p['bg_alt']}, {p['border']}, {p['border']}, {p['bg']}, {p['border']}, {p['fg_dim']}, {p['fg_dim']}, {p['fg_dim']}, {p['bg']}, {p['bg']}, {p['bg']}, {p['bg_alt']}, {p['fg_dim']}, {p['fg_dim']}, {p['danger']}, {p['bg_alt']}, {p['fg_dim']}, {p['bg_alt']}, {p['fg_dim']}, {p['fg_dim']}
inactive_colors={p['fg']}, {p['bg_alt']}, {p['border']}, {p['border']}, {p['bg']}, {p['border']}, {p['fg']}, {p['fg_bright']}, {p['fg']}, {p['bg']}, {p['bg']}, {p['bg']}, {p['hover_bg']}, {p['fg_bright']}, {p['fg']}, {p['danger']}, {p['bg_alt']}, {p['fg']}, {p['bg_alt']}, {p['fg']}, {p['fg_dim']}
"""

for qt_ver in ("qt5ct", "qt6ct"):
    c_dir = f"{DOTS}/config/{qt_ver}/colors"
    os.makedirs(c_dir, exist_ok=True)
    color_file = f"{c_dir}/rice.conf"
    with open(color_file, "w", encoding="utf-8") as f:
        f.write(qt_palette)
    conf_file = f"{DOTS}/config/{qt_ver}/{qt_ver}.conf"
    with open(conf_file, "w", encoding="utf-8") as f:
        f.write(f"""[Appearance]
color_scheme_path={color_file}
custom_palette=true
style=Fusion

[Fonts]
fixed="{s['font']},11,-1,5,50,0,0,0,0,0"
general="{s['font']},11,-1,5,50,0,0,0,0,0"
""")

# 14. Чистая генерация rice-overrides.kdl для Niri
over_cfg = f"{DOTS}/config/niri/rice-overrides.kdl"
niri_sec = cfg.get("niri", {})
out_lines = ["// Auto-generated by apply.py — do not edit manually"]

if not s.get("animations", True):
    out_lines.append("animations { off; }")

# Обои: "asciieye", "image" (swww) или "none"
wp_mode = s.get("wallpaper_mode", "asciieye" if s.get("wallpaper_enabled", True) else "none")
wp_path = s.get("wallpaper_path", "")
if wp_mode == "asciieye":
    out_lines.append(f'spawn-at-startup "env" "LD_PRELOAD=/usr/lib/libgtk4-layer-shell.so" "python" "{DOTS}/extras/asciieye/asciieye_bg.py"')
elif wp_mode == "image" and wp_path:
    out_lines.append('spawn-at-startup "swww-daemon"')
    out_lines.append(f'spawn-at-startup "swww" "img" "{wp_path}" "--transition-type" "none"')

idle_sec = s.get("idle_sec", 300)
if idle_sec > 0:
    lock_sh = f"{HOME}/.config/gtklock/lock.sh"
    out_lines.append(f'spawn-at-startup "swayidle" "-w" "timeout" "{idle_sec}" "{lock_sh}" "before-sleep" "{lock_sh}"')

# Layout (gaps, focus-ring, default-column-width)
lay = niri_sec.get("layout", {})
rw = int(lay.get("ring_width", 2))
lblk = ["layout {"]
if "gaps" in lay:
    lblk.append(f'    gaps {lay["gaps"]}')
if "col_width" in lay:
    lblk.append(f'    default-column-width {{ proportion {lay["col_width"]}; }}')
if rw <= 0:
    lblk.append("    focus-ring { off; }")
else:
    lblk.append(f'    focus-ring {{\n        width {rw}\n        active-color "{p["fg"]}"\n        inactive-color "{p["border"]}"\n    }}')
lblk.append("}")
out_lines.append("\n".join(lblk))

# Мониторы из [niri.outputs]
for out_name, odata in niri_sec.get("outputs", {}).items():
    blk = [f'output "{out_name}" {{']
    if odata.get("mode"):  blk.append(f'    mode "{odata["mode"]}"')
    if odata.get("scale"): blk.append(f'    scale {odata["scale"]}')
    if odata.get("pos"):   blk.append(f'    position {odata["pos"]}')
    blk.append("}")
    out_lines.append("\n".join(blk))

# Устройства ввода из [niri.input]
inp_data = niri_sec.get("input", {})
if inp_data:
    blk = ["input {"]
    if "mouse_speed" in inp_data or "nat_scroll" in inp_data:
        blk.append("    mouse {")
        if "mouse_speed" in inp_data:
            blk.append(f'        accel-speed {inp_data["mouse_speed"]}')
        if inp_data.get("nat_scroll"):
            blk.append("        natural-scroll")
        blk.append("    }")
    if "kb_options" in inp_data:
        blk.append("    keyboard {\n        xkb {")
        blk.append(f'            options "{inp_data["kb_options"]}"')
        blk.append("        }\n    }")
    blk.append("}")
    out_lines.append("\n".join(blk))

# Пользовательские Window Rules из [niri.rules]
for r_id, rdata in niri_sec.get("rules", {}).items():
    match_str = rdata.get("match", "")
    if not match_str:
        continue
    rblk = ["window-rule {", f'    match {match_str}']
    if rdata.get("floating") is True:
        rblk.append("    open-floating true")
    elif rdata.get("floating") is False:
        rblk.append("    open-floating false")
    if rdata.get("maximized"):
        rblk.append("    open-maximized true")
    if rdata.get("width"):
        w_val = str(rdata["width"])
        if "." in w_val:
            rblk.append(f"    default-column-width {{ proportion {w_val}; }}")
        else:
            rblk.append(f"    default-column-width {{ fixed {w_val}; }}")
    if rdata.get("height"):
        h_val = str(rdata["height"])
        if "." in h_val:
            rblk.append(f"    default-window-height {{ proportion {h_val}; }}")
        else:
            rblk.append(f"    default-window-height {{ fixed {h_val}; }}")
    if rdata.get("opacity"):
        op_v = str(rdata["opacity"]).strip()
        if "." not in op_v: op_v += ".0"
        rblk.append(f"    opacity {op_v}")
    rblk.append("}")
    out_lines.append("\n".join(rblk))

# Пользовательские Keybinds из [niri.binds]
binds_data = niri_sec.get("binds", {})
if binds_data:
    bblk = ["binds {"]
    for b_key, b_cmd in binds_data.items():
        bblk.append(f'    {b_key} {{ {b_cmd.rstrip(";")}; }}')
    bblk.append("}")
    out_lines.append("\n".join(bblk))

with open(over_cfg, "w", encoding="utf-8") as f:
    f.write("\n\n".join(out_lines) + "\n")

# Прозрачность Kitty
try:
    op_float = round(int(op, 16) / 255.0, 2)
except Exception:
    op_float = 0.95
k_theme = f"{DOTS}/config/kitty/current-theme.conf"
if os.path.isfile(k_theme):
    kt = open(k_theme, encoding="utf-8").read()
    kt = re.sub(r"(?m)^background_opacity.*$\n?", "", kt)
    kt += f"\nbackground_opacity {op_float}\n"
    open(k_theme, "w", encoding="utf-8").write(kt)
    subprocess.run(["killall", "-SIGUSR1", "kitty"], stderr=subprocess.DEVNULL)

# 15. Интеграция TUI-темы textfox для Firefox из theme.toml
import glob as _glob, shutil as _shutil
tf_src = f"{DOTS}/extras/textfox/chrome"
if os.path.isdir(tf_src):
    for _prof in (_glob.glob(f"{HOME}/.config/mozilla/firefox/*.Profile*") + _glob.glob(f"{HOME}/.config/mozilla/firefox/*.default*") + _glob.glob(f"{HOME}/.mozilla/firefox/*.default*")):
        ff_chrome = f"{_prof}/chrome"
        _shutil.copytree(tf_src, ff_chrome, dirs_exist_ok=True)
        tf_vars = f"""
/* Auto-generated palette from theme.toml */
:root {{
  --tf-bg: {p['bg']} !important;
  --tf-accent: {p['fg']} !important;
  --tf-border: {p['border']} !important;
  --tf-border-transition: {p['fg']} !important;
  --tf-font-family: "{s['font']}", monospace !important;
}}
#navigator-toolbox:focus-within,
#sidebar-box:focus-within,
#tabbrowser-tabbox:focus-within {{
  --tf-border: {p['fg']} !important;
}}
"""
        web_canvas = '\n@-moz-document url-prefix("http://"), url-prefix("https://") { html { background-color: #ffffff; } }\n'
        for css_name in ("userChrome.css", "userContent.css"):
            target_css = f"{ff_chrome}/{css_name}"
            if os.path.isfile(target_css):
                cur = open(target_css, encoding="utf-8").read()
                extra = web_canvas if css_name == "userContent.css" else ""
                open(target_css, "w", encoding="utf-8").write(cur + tf_vars + extra)

# 16. Генерация цветовой схемы для Vim / Neovim
vim_colors = f"""hi clear
if exists("syntax_on")
  syntax reset
endif
let g:colors_name = "rice"
hi Normal       guifg={p['fg']} guibg={p['bg']}
hi NonText      guifg={p['border']} guibg={p['bg']}
hi LineNr       guifg={p['fg_dim']} guibg={p['bg_alt']}
hi CursorLine   guibg={p['bg_alt']}
hi CursorLineNr guifg={p['fg_bright']} guibg={p['bg_alt']} gui=bold
hi Visual       guifg={p['fg_bright']} guibg={p['hover_bg']}
hi Search       guifg={p['bg']} guibg={p['fg_bright']} gui=bold
hi StatusLine   guifg={p['fg_bright']} guibg={p['hover_bg']} gui=bold
hi StatusLineNC guifg={p['fg_dim']} guibg={p['bg_alt']}
hi VertSplit    guifg={p['border']} guibg={p['bg']}
hi Comment      guifg={p['fg_dim']} gui=italic
hi String       guifg={p['fg_bright']}
hi Statement    guifg={p['fg_bright']} gui=bold
hi Type         guifg={p['fg']} gui=bold
hi Constant     guifg={p['fg_bright']}
hi Error        guifg={p['danger']} guibg={p['danger_bg']}
"""
os.makedirs(f"{DOTS}/config/vim/colors", exist_ok=True)
open(f"{DOTS}/config/vim/colors/rice.vim", "w", encoding="utf-8").write(vim_colors)

# 17. Синхронизация цветов экрана входа Ly (/etc/ly/config.ini)
if os.path.isfile("/etc/ly/config.ini"):
    newt_c = p.get("newt", "green")
    tb_fg = {"green": "0x00000002", "yellow": "0x00000003", "cyan": "0x00000006", "white": "0x00000007"}.get(newt_c, "0x00000002")
    ly_txt = open("/etc/ly/config.ini", encoding="utf-8").read()
    repls = {
        "full_color": "false",
        "bg": "0x00000000",
        "fg": tb_fg,
        "border_fg": tb_fg,
        "error_fg": "0x00000001",
    }
    for k, v in repls.items():
        ly_txt = re.sub(rf'(?m)^#?\s*{k}\s*=.*$', f'{k} = {v}', ly_txt)
    os.makedirs(f"{DOTS}/config/ly", exist_ok=True)
    ly_local = f"{DOTS}/config/ly/config.ini"
    open(ly_local, "w", encoding="utf-8").write(ly_txt)
    subprocess.run(["sudo", "-n", "/usr/bin/cp", ly_local, "/etc/ly/config.ini"], stderr=subprocess.DEVNULL)

# 18. Смена центрального символа в живых обоях asciieye
wp_logo = s.get("wallpaper_logo", "")
if wp_logo and os.path.isfile(wp_logo):
    import shutil as _sh
    for _d in (f"{DOTS}/extras/asciieye", f"{HOME}/.config/quickshell", f"{HOME}/asciieye"):
        if os.path.isdir(_d):
            _sh.copy2(wp_logo, f"{_d}/arch-seal.png")

# 19. Синхронизация темы Vesktop (system24.theme.css) с theme.toml
v_css = f"{DOTS}/config/vesktop/themes/system24.theme.css"
if os.path.isfile(v_css):
    vt = open(v_css, encoding="utf-8").read()
    vt = re.sub(r'(?ms)/\* RICE_PALETTE_START \*/.*?/\* RICE_PALETTE_END \*/\n?', '', vt)
    override = f"""/* RICE_PALETTE_START */
:root {{
  --font: "{s['font']}", monospace !important;
  --code-font: "{s['font']}", monospace !important;
  --accent-1: {p['fg_bright']} !important;
  --accent-2: {p['fg']} !important;
  --accent-3: {p['fg']} !important;
  --accent-4: {p['fg_dim']} !important;
  --accent-5: {p['border']} !important;
  --accent-new: {p['danger']} !important;
  --bg-1: {p['hover_bg']} !important;
  --bg-2: {p['bg_alt']} !important;
  --bg-3: {p['bg']} !important;
  --bg-4: {p['bg']} !important;
  --hover: {p['hover_bg']} !important;
  --active: {p['hover_bg']} !important;
  --text-1: {p['fg_bright']} !important;
  --text-2: {p['fg']} !important;
  --text-3: {p['fg']} !important;
  --text-4: {p['fg_dim']} !important;
  --text-5: {p['border']} !important;
  --border-light: {p['border']} !important;
  --border: {p['border']} !important;
  --border-hover: {p['fg']} !important;
}}
/* RICE_PALETTE_END */
"""
    open(v_css, "w", encoding="utf-8").write(vt.rstrip() + "\n\n" + override)

# 20. Синхронизация промпта Fish (Tide) с палитрой theme.toml
if os.path.isfile("/usr/bin/fish"):
    bg_h = p["hover_bg"].lstrip("#")
    bg_a = p["bg_alt"].lstrip("#")
    fg_b = p["fg_bright"].lstrip("#")
    fg_n = p["fg"].lstrip("#")
    dng  = p["danger"].lstrip("#")
    dng_bg = p["danger_bg"].lstrip("#")
    fg_d = p["fg_dim"].lstrip("#")
    fish_cmds = [
        "set -U tide_git_bg_color normal",
        "set -U tide_git_bg_color_unstable normal",
        "set -U tide_git_bg_color_urgent normal",
        f"set -U tide_git_color_branch {fg_d}",
        f"set -U tide_git_color_dirty {fg_n}",
        f"set -U tide_git_color_untracked {fg_n}",
        f"set -U tide_git_color_staged {fg_b}",
        f"set -U tide_pwd_color_dirs {fg_b}",
        f"set -U tide_pwd_color_anchors {fg_b}",
        f"set -U tide_character_color {fg_b}",
        f"set -U tide_character_color_failure {dng}",
        f"set -U tide_os_color {fg_b}",
        f"set -U tide_os_bg_color normal",
        f"set -U tide_term_color {fg_b}",
        f"set -U tide_term_bg_color {bg_h}",
        f"set -U tide_status_color {fg_n}",
        f"set -U tide_status_bg_color normal",
        f"set -U tide_status_color_failure {dng}",
        f"set -U tide_status_bg_color_failure normal",
        f"set -U tide_cmd_duration_color {fg_d}",
        f"set -U tide_cmd_duration_bg_color normal",
        f"set -U tide_time_color {fg_d}",
        f"set -U tide_time_bg_color normal",
        "set -U tide_time_format '%d.%m.%y %H:%M:%S'",
    ]
    subprocess.run(["fish", "-c", "; ".join(fish_cmds)], stderr=subprocess.DEVNULL)

# 21. Перезапуск asciieye при обновлении палитры
eye_py = f"{DOTS}/extras/asciieye/asciieye_bg.py"
if s.get("wallpaper_mode") == "asciieye" and os.path.isfile(eye_py):
    subprocess.run(["pkill", "-9", "-f", "[a]sciieye_bg.py"], stderr=subprocess.DEVNULL)
    env = os.environ.copy()
    env["LD_PRELOAD"] = "/usr/lib/libgtk4-layer-shell.so"
    subprocess.Popen(["python3", eye_py], env=env, start_new_session=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
# 22. Генерация палитры для lsd (colors.yaml + 24-bit LS_COLORS)
os.makedirs(f"{DOTS}/config/lsd", exist_ok=True)
def _ansi_fg(h, bold=False, ul=False):
    h = h.lstrip("#")
    r, g, b = int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)
    prefix = ("1;" if bold else "") + ("4;" if ul else "")
    return f"{prefix}38;2;{r};{g};{b}"

ls_str = ":".join([
    f"di={_ansi_fg(p['fg_dim'])}",
    f"fi={_ansi_fg(p['fg'])}",
    f"ex={_ansi_fg(p['fg_bright'], bold=True)}",
    f"ln={_ansi_fg(p['fg_bright'], ul=True)}",
    f"or={_ansi_fg(p['danger'], ul=True)}",
])

os.makedirs(f"{HOME}/.config/environment.d", exist_ok=True)
open(f"{HOME}/.config/environment.d/90-ls-colors.conf", "w", encoding="utf-8").write(f'LS_COLORS="{ls_str}"\n')
open(f"{DOTS}/config/lsd/ls_colors.env", "w", encoding="utf-8").write(ls_str)

lsd_colors = f"""user: "{p['fg_dim']}"
group: "{p['border']}"
permission:
  read: "{p['fg']}"
  write: "{p['fg_bright']}"
  exec: "{p['danger']}"
  exec-sticky: "{p['fg_bright']}"
  no-access: "{p['border']}"
date:
  hour-old: "{p['fg_bright']}"
  day-old: "{p['fg']}"
  older: "{p['fg_dim']}"
size:
  none: "{p['border']}"
  small: "{p['fg_dim']}"
  medium: "{p['fg']}"
  large: "{p['fg_bright']}"
links:
  valid: "{p['fg_bright']}"
  invalid: "{p['danger']}"
tree-edge: "{p['border']}"
"""
open(f"{DOTS}/config/lsd/colors.yaml", "w", encoding="utf-8").write(lsd_colors)
if os.path.isfile("/usr/bin/fish"):
    subprocess.run(["fish", "-c", f"set -Ux LS_COLORS '{ls_str}'"], stderr=subprocess.DEVNULL)

# 23. Генерация темы и окружения для Zsh (Oh My Zsh / Powerlevel10k), Bash и Brush
os.makedirs(f"{DOTS}/config/shell", exist_ok=True)
rice_sh = f"""# Auto-generated by apply.py — DO NOT EDIT MANUALLY
export LS_COLORS="{ls_str}"

if [ -n "$ZSH_VERSION" ]; then
    export ZSH_AUTOSUGGEST_HIGHLIGHT_STYLE="fg={p['fg_dim']}"
    typeset -gA ZSH_HIGHLIGHT_STYLES
    ZSH_HIGHLIGHT_STYLES[command]="fg={p['fg_bright']},bold"
    ZSH_HIGHLIGHT_STYLES[builtin]="fg={p['fg_bright']}"
    ZSH_HIGHLIGHT_STYLES[alias]="fg={p['fg_bright']}"
    ZSH_HIGHLIGHT_STYLES[path]="fg={p['fg']},underline"
    ZSH_HIGHLIGHT_STYLES[unknown-token]="fg={p['danger']},bold"

    typeset -g POWERLEVEL9K_MODE=nerdfont-v3
    typeset -g POWERLEVEL9K_DIR_FOREGROUND="{p['fg_bright']}"
    typeset -g POWERLEVEL9K_DIR_SHORTENED_FOREGROUND="{p['fg']}"
    typeset -g POWERLEVEL9K_DIR_ANCHOR_FOREGROUND="{p['fg_bright']}"
    typeset -g POWERLEVEL9K_VCS_CLEAN_FOREGROUND="{p['fg_dim']}"
    typeset -g POWERLEVEL9K_VCS_MODIFIED_FOREGROUND="{p['fg']}"
    typeset -g POWERLEVEL9K_VCS_UNTRACKED_FOREGROUND="{p['fg']}"
    typeset -g POWERLEVEL9K_VCS_CONFLICTED_FOREGROUND="{p['danger']}"
    typeset -g POWERLEVEL9K_PROMPT_CHAR_OK_VIINS_FOREGROUND="{p['fg_bright']}"
    typeset -g POWERLEVEL9K_PROMPT_CHAR_ERROR_VIINS_FOREGROUND="{p['danger']}"
    typeset -g POWERLEVEL9K_OS_ICON_FOREGROUND="{p['fg_bright']}"
fi
"""
open(f"{DOTS}/config/shell/rice-env.sh", "w", encoding="utf-8").write(rice_sh)

for rc in (f"{HOME}/.zshrc", f"{HOME}/.brushrc"):
    if os.path.isfile(rc):
        rct = open(rc, encoding="utf-8").read()
        inc = '[ -f "$HOME/dotfiles/config/shell/rice-env.sh" ] && source "$HOME/dotfiles/config/shell/rice-env.sh"'
        if "rice-env.sh" not in rct:
            open(rc, "w", encoding="utf-8").write(rct.rstrip() + "\n\n" + inc + "\n")

# 24. Синхронизация шрифта терминала Kitty (kitty.conf) и живая перезагрузка
k_conf = f"{DOTS}/config/kitty/kitty.conf"
if os.path.isfile(k_conf):
    kt = open(k_conf, encoding="utf-8").read()
    if re.search(r'(?m)^font_family\s+', kt):
        kt = re.sub(r'(?m)^font_family\s+.*$', f"font_family      {s['font']}", kt)
    else:
        kt = f"font_family      {s['font']}\n" + kt
    open(k_conf, "w", encoding="utf-8").write(kt)
    subprocess.run(["pkill", "-USR1", "-x", "kitty"], stderr=subprocess.DEVNULL)

# 25. Обновляем стиль и шрифт всплывающего календаря Waybar (tooltip)
wb_css = f"{DOTS}/config/waybar/style.css"
if os.path.isfile(wb_css):
    wt = open(wb_css, encoding="utf-8").read()
    pos = wt.find("tooltip, tooltip label {")
    if pos != -1:
        wt = wt[:pos].rstrip()
    wb_bg = p.get("bg", "#050a05")
    wb_fg = p.get("fg", "#7fdf7f")
    wb_bd = p.get("border", "#7fdf7f")
    rule = f'\n\ntooltip, tooltip label {{\n  background-color: {wb_bg};\n  border: 1px solid {wb_bd};\n  color: {wb_fg};\n  font-family: "{s["font"]}", monospace;\n}}\n'
    open(wb_css, "w", encoding="utf-8").write(wt + rule)
    subprocess.run("killall waybar 2>/dev/null; niri msg action spawn -- waybar", shell=True)

# 26. Генерация полной темы для файлового менеджера Elio (~/.config/elio/theme.toml)
os.makedirs(f"{DOTS}/config/elio", exist_ok=True)
elio_toml = f"""# Auto-generated by apply.py
[palette]
bg = "{p['bg']}"
chrome = "{p['bg_alt']}"
chrome_alt = "{p['hover_bg']}"
chip_text = "{p['fg_bright']}"
panel = "{p['bg']}"
panel_alt = "{p['bg_alt']}"
surface = "{p['bg_alt']}"
border = "{p['border']}"
text = "{p['fg']}"
muted = "{p['fg_dim']}"
colored_names = false
accent = "{p['fg_bright']}"
accent_soft = "{p['hover_bg']}"
accent_text = "{p['bg']}"
selected_bg = "{p['hover_bg']}"
selected_border = "{p['fg_bright']}"
selection_bar = "{p['fg_bright']}"
cut_bar = "{p['danger']}"
progress_bar = "{p['fg_bright']}"
trash_bar = "{p['danger']}"
restore_bar = "{p['fg']}"
sidebar_active = "{p['hover_bg']}"
button_bg = "{p['bg_alt']}"
button_disabled_bg = "{p['bg']}"
path_bg = "{p['bg_alt']}"

[focused_entry]
fg = "{p['bg']}"
bg = "{p['fg']}"
bold = true

[preview.code]
fg = "{p['fg']}"
bg = "{p['bg']}"
selection_bg = "{p['hover_bg']}"
selection_fg = "{p['fg_bright']}"
caret = "{p['fg_bright']}"
line_highlight = "{p['bg_alt']}"
line_number = "{p['fg_dim']}"
comment = "{p['fg_dim']}"
string = "{p['fg_bright']}"
constant = "{p['fg_bright']}"
keyword = "{p['fg_bright']}"
function = "{p['fg']}"
type = "{p['fg']}"
parameter = "{p['fg']}"
operator = "{p['fg_dim']}"
macro = "{p['danger']}"
invalid = "{p['danger']}"
"""
open(f"{DOTS}/config/elio/theme.toml", "w", encoding="utf-8").write(elio_toml)

# 27. Дополнительные параметры Niri (corner-radius, shadow, focus-follows-mouse)
kdl_ov = f"{DOTS}/config/niri/rice-overrides.kdl"
if os.path.isfile(kdl_ov):
    kt = open(kdl_ov, encoding="utf-8").read()
    rad = int(s.get("corner_radius", 0))
    shd = "on" if s.get("window_shadow", False) else "off"
    ffm = "focus-follows-mouse max-scroll-amount=\"0%\"" if s.get("focus_follows_mouse", False) else ""
    extra_block = f"""
// Auto-generated nirimod-style rules
window-rule {{
    geometry-corner-radius {rad}
    clip-to-geometry true
    shadow {{
        {shd}
        softness 18
        spread 2
        color "{p['bg']}"
    }}
}}
input {{
    {ffm}
}}
"""
    if "// Auto-generated nirimod-style rules" in kt:
        kt = kt.split("// Auto-generated nirimod-style rules")[0].rstrip() + "\n" + extra_block
    else:
        kt = kt.rstrip() + "\n" + extra_block
    open(kdl_ov, "w", encoding="utf-8").write(kt)
    subprocess.run(["niri", "msg", "action", "load-config-file"], stderr=subprocess.DEVNULL)
