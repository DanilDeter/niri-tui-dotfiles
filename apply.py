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

color3  {p['fg']}
color11 {p['fg_bright']}

color4  {p['fg_dim']}
color12 {p['fg']}

color5  {p['fg_dim']}
color13 {p['fg_bright']}

color6  {p['fg']}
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
eye_json = "/home/danil/asciieye/wlp-ng/project.json"
eye_script = "/home/danil/.config/quickshell/asciieye_bg.py"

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
    out_lines.append(f'spawn-at-startup "env" "LD_PRELOAD=/usr/lib/libgtk4-layer-shell.so" "python" "{HOME}/.config/quickshell/asciieye_bg.py"')
elif wp_mode == "image" and wp_path:
    out_lines.append('spawn-at-startup "swww-daemon"')
    out_lines.append(f'spawn-at-startup "swww" "img" "{wp_path}" "--transition-type" "none"')

idle_sec = s.get("idle_sec", 300)
if idle_sec > 0:
    lock_sh = f"{HOME}/.config/gtklock/lock.sh"
    out_lines.append(f'spawn-at-startup "swayidle" "-w" "timeout" "{idle_sec}" "{lock_sh}" "before-sleep" "{lock_sh}"')

# Layout (gaps, focus-ring, default-column-width)
lay = niri_sec.get("layout", {})
if lay:
    lblk = ["layout {"]
    if "gaps" in lay:
        lblk.append(f'    gaps {lay["gaps"]}')
    if "col_width" in lay:
        lblk.append(f'    default-column-width {{ proportion {lay["col_width"]}; }}')
    if "ring_width" in lay:
        rw = int(lay["ring_width"])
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
    if rdata.get("opacity"):
        rblk.append(f'    opacity {rdata["opacity"]}')
    rblk.append("}")
    out_lines.append("\n".join(rblk))

# Пользовательские Keybinds из [niri.binds]
binds_data = niri_sec.get("binds", {})
if binds_data:
    bblk = ["binds {"]
    for b_key, b_cmd in binds_data.items():
        bblk.append(f'    {b_key} {{ {b_cmd}; }}')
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
