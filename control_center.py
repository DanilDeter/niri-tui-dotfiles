#!/usr/bin/env python3
from dataclasses import replace
from textual.binding import Binding
from os_pkg import detect_os_family, pkg_install_cmd, pkg_remove_cmd
import argparse, asyncio, sys, json, os, re, shutil, subprocess, tomllib
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import Button, Footer, Header, Input, Label, ListItem, ListView, Static

HOME = os.path.expanduser("~")
DOTS = f"{HOME}/dotfiles"
NIRI_CFG = f"{DOTS}/config/niri/config.kdl"
OVER_CFG = f"{DOTS}/config/niri/rice-overrides.kdl"
EYE_SCRIPT = f"{DOTS}/extras/asciieye/asciieye_bg.py"
LOCK_SCRIPT = f"{HOME}/.config/gtklock/lock.sh"

PRESETS = {
    "Matrix Phosphor": {
        "bg": "#0a0f0a", "bg_alt": "#0d140d", "border": "#2d5f2d",
        "hover_bg": "#1f4d1f", "fg": "#7fdf7f", "fg_bright": "#a5f0a5",
        "fg_dim": "#5fbf5f", "danger": "#ff4d4d", "danger_bg": "#2a0f0f",
        "calinator": "match-omarchy", "newt": "green"
    },
    "Amber CRT": {
        "bg": "#120c04", "bg_alt": "#1a1106", "border": "#664411",
        "hover_bg": "#3d280a", "fg": "#ffb000", "fg_bright": "#ffd266",
        "fg_dim": "#b37b00", "danger": "#ff4d4d", "danger_bg": "#2a0f0f",
        "calinator": "gruvbox-dark", "newt": "yellow"
    },
    "Cyber Cyan": {
        "bg": "#060e12", "bg_alt": "#09151c", "border": "#1b4f66",
        "hover_bg": "#113342", "fg": "#5ce1e6", "fg_bright": "#a6f6f9",
        "fg_dim": "#3a9ca1", "danger": "#ff4d4d", "danger_bg": "#2a0f0f",
        "calinator": "tokyo-night", "newt": "cyan"
    },
    "Monochrome Paper": {
        "bg": "#0d0d0d", "bg_alt": "#161616", "border": "#444444",
        "hover_bg": "#2a2a2a", "fg": "#d0d0d0", "fg_bright": "#ffffff",
        "fg_dim": "#888888", "danger": "#ff5555", "danger_bg": "#261010",
        "calinator": "nord", "newt": "white"
    }
}

def detect_lang(cfg_sys: dict) -> str:
    forced = cfg_sys.get("lang", "auto")
    if forced in ("ru", "en"):
        return forced
    env_lang = os.environ.get("LC_ALL") or os.environ.get("LANG") or "en"
    return "ru" if env_lang.lower().startswith("ru") else "en"

EN_MAP = {
    "[ РАЗДЕЛЫ ]": "[ SECTIONS ]",
    "[ ПАРАМЕТРЫ ]": "[ PARAMETERS ]",
    "[ ИНСПЕКТОР ]": "[ INSPECTOR ]",
    "1. Визуал и Темы": "1. Visuals & Themes",
    "2. Дисплеи": "2. Displays",
    "3. Устройства": "3. Devices",
    "4. Система": "4. System",
    "5. Правила окон": "5. Window Rules",
    "6. Горячие клавиши": "6. Keybindings",
    "7. Приложения и Модули": "7. Apps & Modules",
    "Готовые темы (Пресеты)": "Theme Presets",
    "Цвет текста (fg)": "Text Color (fg)",
    "Яркий акцент (fg_bright)": "Bright Accent (fg_bright)",
    "Цвет рамок (border)": "Border Color (border)",
    "Основной фон (bg)": "Background Color (bg)",
    "Фон выделения (hover)": "Selection Highlight (hover)",
    "Прозрачность окон": "Window Opacity",
    "Анимации окон Niri": "Niri Animations",
    "Отступы окон (gaps)": "Window Gaps",
    "Ширина окна по умолч.": "Default Column Width",
    "Рамка активного окна": "Focus Ring Width",
    "Скругление углов окон": "Window Corner Radius",
    "Тени окон (shadow)": "Window Shadows (shadow)",
    "Фокус за мышью": "Focus Follows Mouse",
    "Шрифт интерфейса": "Interface Font",
    "Конструктор Waybar": "Waybar Module Builder",
    "Обзор мониторов": "Monitors Overview",
    "Настроить DP-2": "Configure DP-2",
    "Настроить HDMI-A-3": "Configure HDMI-A-3",
    "Скорость мыши (accel)": "Mouse Speed (accel)",
    "Инверсия прокрутки": "Natural Scrolling",
    "Переключение раскладки": "Keyboard Layout Toggle",
    "Микшер звука (wiremix)": "Audio Mixer (wiremix)",
    "Сеть и Wi-Fi (wlctl)": "Network & Wi-Fi (wlctl)",
    "Bluetooth (bluetui)": "Bluetooth (bluetui)",
    "USB и Накопители": "USB & Storage",
    "Обои рабочего стола": "Desktop Wallpaper",
    "Автоблокировка экрана": "Auto-Lock Idle Timer",
    "Профиль питания": "Power Profile",
    "Город погоды": "Weather Location",
    "Курсы валют (qalc)": "Calculator Rates (qalc)",
    "Язык интерфейса (RU / EN)": "Interface Language (RU / EN)",
    "Монитор ресурсов (sysdash)": "Resource Monitor (sysdash)",
    "Бэкап в Git (dotfiles)": "Git Backup (dotfiles)",
    "Обновление райса (GitHub)": "Check for Updates (GitHub)",
    "Заблокировать сейчас": "Lock Screen Now",
    "Погода и карты (linecast)": "Weather & Radar (linecast)",
    "Погода в tooltip (SkyCast)": "Tooltip Weather (SkyCast)",
    "TUI-календарь (calinator)": "TUI Calendar (calinator)",
    "Калькулятор и валюты (qalc)": "Calculator & Currency (qalc)",
    "Деинсталлятор (veet)": "App Uninstaller (veet)",
    "Аудиоплеер (kew)": "Music Player (kew)",
    "Инспектор USB (usbtree)": "USB Inspector (usbtree)",
    "Магазин TUI (tuistore)": "TUI App Store (tuistore)",
}

CATEGORIES = [
    ("visual", "1. Визуал и Темы"),
    ("displays", "2. Дисплеи"),
    ("devices", "3. Устройства"),
    ("system", "4. Система"),
    ("rules", "5. Правила окон"),
    ("keybinds", "6. Горячие клавиши"),
    ("apps", "7. Приложения и Модули"),
]

STATIC_ITEMS = {
    "visual": [
        ("presets", "Готовые темы (Пресеты)"),
        ("c_fg", "Цвет текста (fg)"),
        ("c_fg_bright", "Яркий акцент (fg_bright)"),
        ("c_border", "Цвет рамок (border)"),
        ("c_bg", "Основной фон (bg)"),
        ("c_hover_bg", "Фон выделения (hover)"),
        ("opacity", "Прозрачность окон"),
        ("animations", "Анимации окон Niri"),
        ("lay_gaps", "Отступы окон (gaps)"),
        ("lay_width", "Ширина окна по умолч."),
        ("lay_ring", "Рамка активного окна"),
        ("lay_radius", "Скругление углов окон"),
        ("lay_shadow", "Тени окон (shadow)"),
        ("focus_mouse", "Фокус за мышью"),
        ("font", "Шрифт интерфейса"),
        ("wb_modules", "Конструктор Waybar"),
    ],
    "displays": [
        ("disp_info", "Обзор мониторов"),
        ("disp_dp2", "Настроить DP-2"),
        ("disp_hdmi", "Настроить HDMI-A-3"),
    ],
    "devices": [
        ("mouse_speed", "Скорость мыши (accel)"),
        ("nat_scroll", "Инверсия прокрутки"),
        ("kb_layout", "Переключение раскладки"),
        ("tui_audio", "Микшер звука (wiremix)"),
        ("tui_net", "Сеть и Wi-Fi (wlctl)"),
        ("tui_bt", "Bluetooth (bluetui)"),
        ("usb", "USB и Накопители"),
    ],
    "apps": [
        ("app_linecast", "Погода и карты (linecast)"),
        ("app_skycast", "Погода в tooltip (SkyCast)"),
        ("app_calinator", "TUI-календарь (calinator)"),
            ("app_qalc", "Калькулятор и валюты (qalc)"),
        ("app_veet", "Деинсталлятор (veet)"),
        ("app_kew", "Аудиоплеер (kew)"),
        ("app_usbtree", "Инспектор USB (usbtree)"),
        ("app_tuistore", "Магазин TUI (tuistore)"),
    ],
    "system": [
        ("wallpaper", "Обои рабочего стола"),
        ("autolock", "Автоблокировка экрана"),
        ("power_prof", "Профиль питания"),
        ("city", "Город погоды"),
            *([("qalc_rates", "Курсы валют (qalc)")] if shutil.which("qalc") else []),
        ("lang", "Язык интерфейса (RU / EN)"),
        ("tui_dash", "Монитор ресурсов (sysdash)"),
        ("git_backup", "Бэкап в Git (dotfiles)"),
        ("updater", "Обновление райса (GitHub)"),
        ("lock_now", "Заблокировать сейчас"),
    ]
}

WB_SHORT = {
    "niri/workspaces": "WS", "clock": "TIME", "custom/weather": "WTHR", "tray": "TRAY", "network": "ETH",
    "cpu": "CPU", "custom/gpu": "GPU", "memory": "MEM", "pulseaudio": "VOL",
    "custom/language": "LANG", "custom/notif": "NTF", "custom/power": "PWR"
}
WB_NAMES = {
    "niri/workspaces": "Рабочие столы",
    "clock": "Дата и время",
    "custom/weather": "Погода (wttr)",
    "tray": "Системный трей",
    "network": "Сеть",
    "cpu": "CPU",
    "custom/gpu": "GPU",
    "memory": "RAM",
    "pulseaudio": "Звук",
    "custom/language": "Раскладка",
    "custom/notif": "Уведомления",
    "custom/power": "Питание"
}

def get_wb_layout():
    cfg_p = f"{DOTS}/config/waybar/config.jsonc"
    txt = open(cfg_p, encoding="utf-8").read()
    def extract_arr(key):
        m = re.search(rf'"{key}"\s*:\s*\[(.*?)\]', txt, flags=re.S)
        return re.findall(r'"([^"]+)"', m.group(1)) if m else []
    return extract_arr("modules-left"), extract_arr("modules-center"), extract_arr("modules-right")

def save_wb_layout(ml, mc, mr):
    cfg_p = f"{DOTS}/config/waybar/config.jsonc"
    txt = open(cfg_p, encoding="utf-8").read()
    txt = re.sub(r'"modules-left"\s*:\s*\[[^\]]*\]', f'"modules-left": {json.dumps(ml)}', txt)
    txt = re.sub(r'"modules-center"\s*:\s*\[[^\]]*\]', f'"modules-center": {json.dumps(mc)}', txt)
    txt = re.sub(r'"modules-right"\s*:\s*\[[^\]]*\]', f'"modules-right": {json.dumps(mr)}', txt)
    open(cfg_p, "w", encoding="utf-8").write(txt)
    subprocess.run("killall waybar 2>/dev/null; nohup waybar >/dev/null 2>&1 &", shell=True)

def cycle_wb_module(mod: str):
    ml, mc, mr = get_wb_layout()
    state = "left" if mod in ml else "center" if mod in mc else "right" if mod in mr else "off"
    nxt = {"left": "center", "center": "right", "right": "off", "off": "left"}[state]
    for lst in (ml, mc, mr):
        if mod in lst: lst.remove(mod)
    if nxt == "left": ml.append(mod)
    elif nxt == "center": mc.append(mod)
    elif nxt == "right": mr.append(mod)
    save_wb_layout(ml, mc, mr)
    return nxt

def drag_wb_module(mod: str, delta: int):
    ml, mc, mr = get_wb_layout()
    zones = [ml, mc, mr]
    for z_idx, lst in enumerate(zones):
        if mod in lst:
            idx = lst.index(mod)
            new_idx = idx + delta
            if 0 <= new_idx < len(lst):
                lst.insert(new_idx, lst.pop(idx))
            elif new_idx < 0 and z_idx > 0:
                lst.pop(idx)
                zones[z_idx - 1].append(mod)
            elif new_idx >= len(lst) and z_idx < 2:
                lst.pop(idx)
                zones[z_idx + 1].insert(0, mod)
            break
    save_wb_layout(ml, mc, mr)

def toggle_wb_module(mod: str):
    ml, mc, mr = get_wb_layout()
    if mod in ml: ml.remove(mod)
    elif mod in mc: mc.remove(mod)
    elif mod in mr: mr.remove(mod)
    else: mr.append(mod)
    save_wb_layout(ml, mc, mr)

CUSTOM_THEMES_FILE = f"{DOTS}/custom_themes.json"

def get_all_presets():
    res = dict(PRESETS)
    if os.path.isfile(CUSTOM_THEMES_FILE):
        try:
            res.update(json.load(open(CUSTOM_THEMES_FILE, encoding="utf-8")))
        except Exception:
            pass
    return res

def save_custom_theme(name: str, pal: dict, cal_theme: str):
    data = {}
    if os.path.isfile(CUSTOM_THEMES_FILE):
        try:
            data = json.load(open(CUSTOM_THEMES_FILE, encoding="utf-8"))
        except Exception:
            pass
    entry = dict(pal)
    entry["calinator"] = cal_theme
    data[name] = entry
    open(CUSTOM_THEMES_FILE, "w", encoding="utf-8").write(json.dumps(data, indent=2, ensure_ascii=False))

def delete_custom_theme(name: str):
    if os.path.isfile(CUSTOM_THEMES_FILE):
        try:
            data = json.load(open(CUSTOM_THEMES_FILE, encoding="utf-8"))
            if name in data:
                del data[name]
                open(CUSTOM_THEMES_FILE, "w", encoding="utf-8").write(json.dumps(data, indent=2, ensure_ascii=False))
        except Exception:
            pass


def find_bin(name: str):
    if shutil.which(name):
        return shutil.which(name)
    home = os.path.expanduser("~")
    for d in (f"{home}/.local/bin", f"{home}/.cargo/bin"):
        cand = os.path.join(d, name)
        if os.path.isfile(cand) and os.access(cand, os.X_OK):
            return cand
    return None

def load_cfg():
    try:
        with open(f"{DOTS}/theme.toml", "rb") as f:
            return tomllib.load(f)
    except Exception:
        return {
            "palette": PRESETS["Matrix Phosphor"],
            "system": {"city": "Yekaterinburg", "opacity": "ee", "animations": True, "idle_sec": 300, "wallpaper_mode": "asciieye"}
        }

def fetch_outputs():
    try:
        return json.loads(subprocess.check_output(["niri", "msg", "-j", "outputs"], text=True))
    except Exception:
        return {}

def parse_kdl_rules():
    rules = []
    for path in (NIRI_CFG, OVER_CFG):
        if not os.path.isfile(path):
            continue
        txt = open(path, encoding="utf-8").read()
        for idx, m in enumerate(re.finditer(r'(?ms)^window-rule\s*\{(.*?)\n\}', txt)):
            body = m.group(1)
            mm = re.search(r'match\s+([^\n]+)', body)
            if mm:
                label = mm.group(1).strip().replace('app-id=', '').replace('"', '')
                rules.append((f"rule_{os.path.basename(path)}_{idx}", f"📁 {label}", mm.group(1).strip(), body))
    return rules

def parse_kdl_binds():
    binds = []
    for path in (NIRI_CFG, OVER_CFG):
        if not os.path.isfile(path):
            continue
        txt = open(path, encoding="utf-8").read()
        bm = re.search(r'(?ms)^binds\s*\{(.*?)\n\}', txt)
        if not bm:
            continue
        for idx, line in enumerate(bm.group(1).splitlines()):
            s = line.strip()
            if not s or s.startswith("//"):
                continue
            m = re.match(r'^([^\s{]+).*?\{\s*(.+?)\s*;?\s*\}$', s)
            if m:
                key, act = m.group(1), m.group(2)
                binds.append((f"bind_{idx}_{key}", f"{key} → {act[:24]}", key, act))
    return binds

class ControlCenter(App):
    _LANG = detect_lang(load_cfg().get("system", {}))
    BINDINGS = [
        Binding("h", "col_left", "Back" if _LANG == "en" else "Назад"),
        Binding("l", "col_right", "Enter" if _LANG == "en" else "Внутрь"),
        Binding("j", "move_down", "Down" if _LANG == "en" else "Вниз"),
        Binding("k", "move_up", "Up" if _LANG == "en" else "Вверх"),
        Binding("q", "quit", "Quit" if _LANG == "en" else "Выход"),
        Binding("left", "col_left", "Back", show=False),
        Binding("right", "col_right", "Enter", show=False),
        Binding("escape", "col_left", "Back", show=False),
        Binding("р", "col_left", "Назад", show=False),
        Binding("д", "col_right", "Внутрь", show=False),
        Binding("о", "move_down", "Вниз", show=False),
        Binding("л", "move_up", "Вверх", show=False),
        Binding("й", "quit", "Выход", show=False),
    ]

    def __init__(self, start_cat="visual"):
        super().__init__()
        self.cfg = load_cfg()
        self.outs = fetch_outputs()
        self.start_cat = start_cat
        self.cur_cat = ""
        self.cur_item = ""
        self.wb_sel = "cpu"
        self.rules_cache = {}
        self.binds_cache = {}
        self.CSS = self.build_css()

    def build_css(self) -> str:
        p = self.cfg.get("palette", PRESETS["Matrix Phosphor"])
        return "\n".join([
            f"Screen {{ background: {p['bg']}; color: {p['fg']}; }}",
            f"Header, Footer {{ background: {p['bg_alt']}; color: {p['fg_bright']}; }}",
            f"Footer > .footer--key {{ background: {p['hover_bg']}; color: {p['fg_bright']}; }}",
            "#cols { height: 1fr; padding: 1; }",
            f".col {{ border: solid {p['border']}; background: {p['bg_alt']}; margin-right: 1; padding: 0 1; }}",
            "#col_cats { width: 26%; }",
            "#col_items { width: 32%; }",
            "#col_edit { width: 1fr; margin-right: 0; padding: 1 2; }",
            f".col:focus-within {{ border: solid {p['fg']}; }}",
            f".col-title {{ color: {p['fg_bright']}; text-style: bold; border-bottom: solid {p['border']}; margin-bottom: 1; }}",
            f"ListView {{ background: {p['bg_alt']}; height: 1fr; }}",
            f"ListItem {{ padding: 0 1; color: {p['fg']}; }}",
            f"ListItem.--highlight {{ background: {p['hover_bg']}; color: {p['fg_bright']}; text-style: bold; }}",
            f"Input {{ border: solid {p['border']}; background: {p['bg']}; color: {p['fg_bright']}; margin: 0 0 1 0; }}",
            f"Input:focus {{ border: solid {p['fg']}; }}",
            f"Button {{ border: solid {p['border']}; background: {p['bg']}; color: {p['fg']}; margin-bottom: 1; width: 100%; }}",
            f"Button:hover, Button:focus {{ background: {p['hover_bg']}; color: {p['fg_bright']}; border: solid {p['fg']}; }}",
            f".preview-box {{ border: solid {p['border']}; padding: 1; margin: 0 0 1 0; background: {p['bg']}; }}",
            f".preview-box:focus {{ border: solid {p['fg']}; }}",
        ])

    def tr(self, s: str) -> str:
        if detect_lang(self.cfg.get("system", {})) == "en":
            return EN_MAP.get(s, s)
        return s

    def loc(self, text: str) -> str:
        lang = detect_lang(self.cfg.get("system", {}))
        if " / " in text:
            parts = text.split(" / ", 1)
            return parts[0] if lang == "en" else parts[1]
        return self.tr(text)

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Horizontal(id="cols"):
            with Vertical(id="col_cats", classes="col"):
                yield Static(self.tr("[ РАЗДЕЛЫ ]"), id="hdr_cats", markup=False, classes="col-title")
                yield ListView(*[ListItem(Label(self.tr(lbl)), id=f"cat_{cid}") for cid, lbl in CATEGORIES], id="lv_cats")
            with Vertical(id="col_items", classes="col"):
                yield Static(self.tr("[ ПАРАМЕТРЫ ]"), id="hdr_items", markup=False, classes="col-title")
                yield ListView(id="lv_items")
            with Vertical(id="col_edit", classes="col"):
                yield Static(self.tr("[ ИНСПЕКТОР ]"), id="hdr_insp", markup=False, classes="col-title")
                yield VerticalScroll(id="inspector_body")
        yield Footer()

    async def on_mount(self) -> None:
        cat_keys = [c[0] for c in CATEGORIES]
        idx = cat_keys.index(self.start_cat) if self.start_cat in cat_keys else 0
        lv_c = self.query_one("#lv_cats", ListView)
        lv_c.index = idx
        await self.populate_items(cat_keys[idx])
        if self.start_cat != "visual":
            self.query_one("#lv_items", ListView).focus()
        else:
            lv_c.focus()

    async def populate_items(self, cat_id: str):
        lv = self.query_one("#lv_items", ListView)
        if cat_id == self.cur_cat and len(lv.children) > 0:
            return
        self.cur_cat = cat_id
        await lv.clear()
        items = []
        if cat_id in STATIC_ITEMS:
            items = STATIC_ITEMS[cat_id]
        elif cat_id == "rules":
            items.append(("rule_new", "➕ Создать новое правило"))
            self.rules_cache.clear()
            for rid, rlbl, rmatch, rbody in parse_kdl_rules():
                safe_id = re.sub(r'[^a-zA-Z0-9_]', '_', rid)
                self.rules_cache[safe_id] = (rmatch, rbody)
                items.append((safe_id, rlbl))
        elif cat_id == "keybinds":
            items.append(("bind_new", "➕ Добавить комбинацию"))
            self.binds_cache.clear()
            for bid, blbl, bkey, bact in parse_kdl_binds():
                safe_id = re.sub(r'[^a-zA-Z0-9_]', '_', bid)
                self.binds_cache[safe_id] = (bkey, bact)
                items.append((safe_id, blbl))

        for iid, lbl in items:
            await lv.append(ListItem(Label(self.tr(lbl)), id=f"itm_{iid}"))
        if items:
            await self.render_inspector(items[0][0])

    async def on_list_view_highlighted(self, event: ListView.Highlighted) -> None:
        if not event.item or not event.item.id:
            return
        eid = event.item.id
        if eid.startswith("cat_"):
            await self.populate_items(eid[4:])
        elif eid.startswith("itm_"):
            await self.render_inspector(eid[4:])

    async def action_col_left(self):
        if self.cur_item == "wb_modules" and self.focused and self.focused.id not in ("lv_cats", "lv_items"):
            ml, mc, mr = get_wb_layout()
            active = ml + mc + mr
            if self.wb_sel in active and active.index(self.wb_sel) > 0:
                self.wb_sel = active[active.index(self.wb_sel) - 1]
                await self.render_inspector("wb_modules")
                prev = self.query("#wb_preview")
                if prev: prev.first().focus()
            return
        if self.focused and self.focused.id not in ("lv_cats", "lv_items"):
            self.query_one("#lv_items", ListView).focus()
        elif self.focused and self.focused.id == "lv_items":
            self.query_one("#lv_cats", ListView).focus()

    async def action_col_right(self):
        if self.cur_item == "wb_modules" and self.focused and self.focused.id not in ("lv_cats", "lv_items"):
            ml, mc, mr = get_wb_layout()
            active = ml + mc + mr
            if self.wb_sel in active and active.index(self.wb_sel) < len(active) - 1:
                self.wb_sel = active[active.index(self.wb_sel) + 1]
                await self.render_inspector("wb_modules")
                prev = self.query("#wb_preview")
                if prev: prev.first().focus()
            return
        if isinstance(self.focused, Input):
            return
        if self.focused and self.focused.id == "lv_cats":
            self.query_one("#lv_items", ListView).focus()
        elif self.focused and self.focused.id == "lv_items":
            btns = self.query("#inspector_body #wb_preview, #inspector_body Button, #inspector_body Input")
            if btns:
                btns.first().focus()

    def action_move_down(self):
        if isinstance(self.focused, ListView):
            self.focused.action_cursor_down()
        else:
            self.screen.focus_next("#inspector_body #wb_preview, #inspector_body Button, #inspector_body Input")

    def action_move_up(self):
        if isinstance(self.focused, ListView):
            self.focused.action_cursor_up()
        else:
            self.screen.focus_previous("#inspector_body #wb_preview, #inspector_body Button, #inspector_body Input")

    async def on_key(self, event) -> None:
        if self.cur_item == "wb_modules" and self.focused and self.focused.id not in ("lv_cats", "lv_items"):
            ml, mc, mr = get_wb_layout()
            active = ml + mc + mr
            if event.key in ("shift+left", "H") and self.wb_sel in active:
                drag_wb_module(self.wb_sel, -1)
                await self.render_inspector("wb_modules")
                prev = self.query("#wb_preview")
                if prev: prev.first().focus()
                event.stop()
                return
            elif event.key in ("shift+right", "L") and self.wb_sel in active:
                drag_wb_module(self.wb_sel, 1)
                await self.render_inspector("wb_modules")
                prev = self.query("#wb_preview")
                if prev: prev.first().focus()
                event.stop()
                return
        if event.key == "escape" and self.focused and self.focused.id not in ("lv_cats", "lv_items"):
            self.query_one("#lv_items", ListView).focus()
            event.stop()
        elif event.key == "down" and not isinstance(self.focused, ListView):
            self.action_move_down()
            event.stop()
        elif event.key == "up" and not isinstance(self.focused, ListView):
            self.action_move_up()
            event.stop()
    async def render_inspector(self, item_id: str):
        self.cur_item = item_id
        box = self.query_one("#inspector_body", VerticalScroll)
        await box.remove_children()
        p = self.cfg.get("palette", PRESETS["Matrix Phosphor"])
        s = self.cfg.get("system", {})
        lay = self.cfg.get("niri", {}).get("layout", {})

        if item_id == "lay_radius":
            cur_r = int(s.get("corner_radius", 0))
            box.mount(Static(f"Window corner radius / Скругление углов (current: {cur_r}px):"))
            for r in (0, 6, 12):
                box.mount(Button(f"{r} px {'(Retro sharp)' if r==0 else ''}", id=f"act_rad_{r}"))
        elif item_id == "lay_shadow":
            cur_sh = bool(s.get("window_shadow", False))
            box.mount(Static(f"Window shadows / Тени окон: {'ON' if cur_sh else 'OFF'}"))
            box.mount(Button("Enable shadows / Включить", id="act_shd_1"))
            box.mount(Button("Disable shadows / Выключить", id="act_shd_0"))
        elif item_id == "focus_mouse":
            cur_ff = bool(s.get("focus_follows_mouse", False))
            box.mount(Static(f"Focus follows mouse / Фокус за мышью: {'ON' if cur_ff else 'OFF'}"))
            box.mount(Button("Enable / Включить", id="act_ffm_1"))
            box.mount(Button("Disable / Выключить", id="act_ffm_0"))
        elif item_id.startswith("app_"):
            app_key = item_id[4:]
            apps_meta = {
                "linecast": ("linecast", "(Theme Sync) Interactive weather, radar, moon & sky (on WTHR click)"),
                "skycast": ("SkyCast", "(Theme Sync) Fastfetch-style weather card (on WTHR hover)"),
                "qalc": ("qalc", "(Theme Sync) CLI/TUI scientific calculator & currency converter (Mod+Shift+C)"),
                "calinator": ("calinator", "(Theme Sync) Minimalist TUI calendar (middle-click clock)"),
                "veet": ("veet", "(Fixed RGB) Smart package & residual config uninstaller"),
                "kew": ("kew", "(Theme Sync) Minimalist terminal music player"),
                "usbtree": ("usbtree", "(Fixed RGB) USB bus topology & power inspector"),
                "tuistore": ("tuistore", "(Fixed RGB) Curated store of 800+ TUI applications"),
            }
            bin_name, desc = apps_meta[app_key]
            is_inst = bool(find_bin(bin_name))
            box.mount(Static(f"[bold]{bin_name}[/] — {desc}"))
            if is_inst:
                box.mount(Static(self.loc("Status: Installed / Статус: Установлено")))
                box.mount(Button(self.loc(f"Launch / Запустить {bin_name}"), id=f"act_apprun_{app_key}"))
                box.mount(Button(self.loc(f"[ Uninstall / Удалить {bin_name} ]"), id=f"act_apprm_{app_key}"))
            else:
                box.mount(Static(self.loc("Status: Not installed / Статус: Не установлено")))
                box.mount(Button(self.loc(f"Install / Установить {bin_name}"), id=f"act_appinst_{app_key}"))
        elif item_id == "font":
            cur_f = s.get("font", "JetBrainsMono Nerd Font")
            box.mount(Static(f"Active font / Текущий шрифт: {cur_f}"))
            box.mount(Button("Refresh font list / Обновить список", id="act_font_refresh"))
            box.mount(Static("Recommended Nerd Fonts (1-click install / apply):"))
            fonts = [
                ("JetBrainsMono Nerd Font", "ttf-jetbrains-mono-nerd", "Crisp coding standard, Cyrillic OK"),
                ("Terminess Nerd Font", "ttf-terminus-nerd", "Classic UNIX pixel bitmap, Cyrillic OK"),
                ("BigBlueTerm437 Nerd Font", "ttf-bigblueterminal-nerd", "Retro IBM/DOS terminal, Latin only"),
            ]
            installed_out = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True).stdout
            for fname, pkg, desc in fonts:
                is_inst = fname.split()[0].lower() in installed_out.lower()
                if is_inst:
                    box.mount(Button(f"Apply: {fname} ({desc})", id=f"act_setfont_{pkg}"))
                else:
                    box.mount(Button(f"Install & Apply: {fname} [{pkg}]", id=f"act_instfont_{pkg}"))
            box.mount(Static("Or enter any installed Nerd Font name:"))
            box.mount(Input(value=cur_f, placeholder="Font family name", id="inp_font"))
            box.mount(Button("Apply custom font", id="act_font"))
        elif item_id == "lang":
            cur_l = s.get("lang", "auto")
            box.mount(Static(f"Interface language / Язык (current: {cur_l}):"))
            box.mount(Button("Auto (System LANG)", id="act_lang_auto"))
            box.mount(Button("Русский (RU)", id="act_lang_ru"))
            box.mount(Button("English (EN)", id="act_lang_en"))
        elif item_id == "updater":
            cur_rev = subprocess.run(["git", "-C", DOTS, "rev-parse", "--short", "HEAD"], capture_output=True, text=True).stdout.strip() or "unknown"
            box.mount(Static(f"Installed commit / Текущая версия: {cur_rev}"))
            box.mount(Button("Check for updates / Проверить обновления", id="act_upd_check"))
            box.mount(Button("Update now (Safe pull + apply)", id="act_upd_run"))
        elif item_id == "presets":
            all_p = get_all_presets()
            box.mount(Static("Выберите тему (встроенные и ваши):"))
            for name in all_p:
                box.mount(Button(name, id=f"act_preset_{name.replace(' ', '_')}"))
                if name not in PRESETS:
                    b_del = Button(f"  └─ Удалить тему «{name}»", id=f"act_deltheme_{name.replace(' ', '_')}")
                    box.mount(b_del)
            box.mount(Static("Сохранить текущие цвета как новую тему:"))
            box.mount(Input(placeholder="Название новой темы (напр. Neon Red)", id="inp_new_theme"))
            box.mount(Button("Сохранить тему", id="act_savetheme"))
        elif item_id.startswith("c_"):
            key = item_id[2:]
            cur_val = p.get(key, "#7fdf7f")
            box.mount(Static(f"Цвет '{key}' (#RRGGBB):"))
            box.mount(Static(f"Текущий: [{cur_val}]██████ {cur_val}[/]", classes="preview-box"))
            box.mount(Input(value=cur_val, id="inp_val"))
            box.mount(Button("Применить цвет", id=f"act_color_{key}"))
        elif item_id == "opacity":
            try:
                cur_pct = round(int(s.get("opacity", "ee"), 16) * 100 / 255)
            except Exception:
                cur_pct = 93
            box.mount(Static(f"Прозрачность окон (0–100%, сейчас {cur_pct}%):"))
            for lbl, val in [("100% (Плотный)", "100"), ("93% (Стандарт)", "93"), ("85% (Полупрозрачный)", "85")]:
                box.mount(Button(lbl, id=f"act_op_{val}"))
            box.mount(Input(value=str(cur_pct), placeholder="Число 0..100", id="inp_val"))
            box.mount(Button("Применить свой %", id="act_op_custom"))
        elif item_id == "animations":
            state = "ВКЛЮЧЕНЫ" if s.get("animations", True) else "ОТКЛЮЧЕНЫ"
            box.mount(Static(f"Анимации Niri сейчас: {state}"))
            box.mount(Button("Включить анимации", id="act_anim_1"))
            box.mount(Button("Отключить анимации", id="act_anim_0"))
        elif item_id == "lay_gaps":
            cur_g = str(lay.get("gaps", 8))
            box.mount(Static(f"Отступы между окнами в px (сейчас {cur_g}):"))
            for val in ["0", "6", "12", "18"]:
                box.mount(Button(f"{val} px", id=f"act_gaps_{val}"))
            box.mount(Input(value=cur_g, placeholder="Число пикселей", id="inp_val"))
            box.mount(Button("Применить отступ", id="act_gaps_custom"))
        elif item_id == "lay_width":
            cur_w = str(lay.get("col_width", 0.5))
            box.mount(Static(f"Ширина нового окна (доля 0.1–1.0, сейчас {cur_w}):"))
            for lbl, val in [("Половина экрана (0.5)", "0.5"), ("Две трети (0.67)", "0.67"), ("Широкое (0.85)", "0.85"), ("На всю ширину (1.0)", "1.0")]:
                box.mount(Button(lbl, id=f"act_width_{val.replace('.', 'p')}"))
            box.mount(Input(value=cur_w, placeholder="Например: 0.75", id="inp_val"))
            box.mount(Button("Применить ширину", id="act_width_custom"))
        elif item_id == "lay_ring":
            cur_r = str(lay.get("ring_width", 1))
            box.mount(Static(f"Толщина рамки активного окна (0 = выкл, сейчас {cur_r}px):"))
            for lbl, val in [("Выключить рамку (0px)", "0"), ("Тонкая TUI (1px)", "1"), ("Средняя (2px)", "2"), ("Толстая (3px)", "3")]:
                box.mount(Button(lbl, id=f"act_ring_{val}"))
            box.mount(Input(value=cur_r, placeholder="Толщина в px", id="inp_val"))
            box.mount(Button("Применить толщину", id="act_ring_custom"))
        elif item_id == "wb_modules":
            ml, mc, mr = get_wb_layout()
            active = ml + mc + mr
            if active and self.wb_sel not in active:
                self.wb_sel = active[0]
            def fmt_zone(lst):
                out = []
                for m in lst:
                    lbl = WB_SHORT.get(m, m.split("/")[-1].upper())
                    out.append(f"[reverse bold]({lbl})[/]" if m == self.wb_sel else f"({lbl})")
                return " ".join(out) if out else "пусто"
            bar_view = f"СЛЕВА:  {fmt_zone(ml)}\nЦЕНТР:  {fmt_zone(mc)}\nСПРАВА: {fmt_zone(mr)}"
            box.mount(Static("←/→ (h/l): выбор │ Shift+←/→ (H/L): двигать │ Enter: скрыть │ Esc: назад"))
            wb_box = Static(bar_view, id="wb_preview", classes="preview-box")
            wb_box.can_focus = True
            box.mount(wb_box)
            box.mount(Button("Скрыть / Вернуть выбранный модуль", id="act_wbtoggle_sel"))
            hidden = [m for m in WB_NAMES if m not in active]
            if hidden:
                box.mount(Static("Скрытые модули (нажмите чтобы вернуть):"))
                for m in hidden:
                    box.mount(Button(f"+ {WB_NAMES[m]}", id=f"act_wbshow_{m.replace('/', '__')}"))
        elif item_id == "disp_info":
            lines = []
            for name, info in self.outs.items():
                modes = info.get("modes", [])
                idx = info.get("current_mode")
                m = modes[idx] if isinstance(idx, int) and 0 <= idx < len(modes) else {}
                w, h, hz = m.get("width", "?"), m.get("height", "?"), m.get("refresh_rate", 0) / 1000
                log = info.get("logical") or {}
                lines.append(f"• {name}: {w}x{h}@{hz:.2f}Hz\n  Scale: {log.get('scale', 1.0)}x | Pos: ({log.get('x', 0)}, {log.get('y', 0)})")
            box.mount(Static("\n\n".join(lines) or "Мониторы не найдены", classes="preview-box"))
        elif item_id in ("disp_dp2", "disp_hdmi"):
            out = "DP-2" if item_id == "disp_dp2" else "HDMI-A-3"
            info = self.outs.get(out, {})
            modes = info.get("modes", [])
            idx = info.get("current_mode")
            m = modes[idx] if isinstance(idx, int) and 0 <= idx < len(modes) else {"width": 1920, "height": 1080, "refresh_rate": 60000}
            log = info.get("logical") or {}
            cur_mode = f"{m['width']}x{m['height']}@{m['refresh_rate']/1000:.3f}"
            cur_scale = str(log.get("scale", 1.0))
            cur_pos = f"{log.get('x', 0)} {log.get('y', 0)}"
            box.mount(Static(f"[ Монитор {out} ]"))
            box.mount(Static("1. Разрешение и частота:"))
            box.mount(Input(value=cur_mode, id="inp_dmode"))
            box.mount(Static("2. Масштаб (Scale):"))
            box.mount(Input(value=cur_scale, id="inp_dscale"))
            box.mount(Static("3. Позиция (X Y через пробел):"))
            box.mount(Input(value=cur_pos, id="inp_dpos"))
            box.mount(Button(f"Применить для {out}", id=f"act_dispcfg_{out}"))
        elif item_id == "mouse_speed":
            box.mount(Static("Скорость мыши (-1.0 до +1.0):"))
            for lbl, key, val in [("Медленно (-0.5)", "slow", "-0.5"), ("Стандарт (0.0)", "norm", "0.0"), ("Быстро (+0.4)", "fast", "0.4")]:
                box.mount(Button(lbl, id=f"act_mspeed_{key}_{val.replace('.', 'p').replace('-', 'm')}"))
            box.mount(Input(value="0.0", placeholder="Например: 0.25", id="inp_val"))
            box.mount(Button("Применить своё значение", id="act_mspeed_custom"))
        elif item_id == "nat_scroll":
            box.mount(Static("Направление прокрутки колёсика:"))
            box.mount(Button("Обычная прокрутка", id="act_nscroll_0"))
            box.mount(Button("Естественная (Natural Scroll)", id="act_nscroll_1"))
        elif item_id == "kb_layout":
            box.mount(Static("XKB-опции смены раскладки:"))
            for lbl, val in [("Alt + Shift", "alt_shift_toggle"), ("Win + Space", "win_space_toggle"), ("Caps Lock", "caps_toggle")]:
                box.mount(Button(lbl, id=f"act_kbl_{val}"))
            box.mount(Input(value="grp:alt_shift_toggle", id="inp_val"))
            box.mount(Button("Применить XKB-строку", id="act_kbl_custom"))
        elif item_id == "tui_audio":
            box.mount(Static("Управление громкостью:"))
            box.mount(Button("Открыть микшер (wiremix)", id="act_run_audio"))
        elif item_id == "tui_net":
            import glob
            has_wifi = len(glob.glob("/sys/class/net/*/wireless")) > 0
            if not has_wifi:
                box.mount(Static("Wi-Fi адаптер не обнаружен (подключён Ethernet):"))
                box.mount(Button("Настроить сеть и IP (nmtui)", id="act_run_net"))
            elif shutil.which("wlctl"):
                box.mount(Static("Управление Wi-Fi (wlctl) и сетью:"))
                box.mount(Button("Открыть Wi-Fi менеджер (wlctl)", id="act_run_net"))
                box.mount(Button("Открыть расширенный nmtui", id="act_run_nmtui"))
            else:
                box.mount(Static("Модуль wlctl для Wi-Fi не установлен:"))
                box.mount(Button("Установить wlctl (yay / AUR)", id="act_aur_wlctl"))
                box.mount(Button("Открыть сеть (nmtui)", id="act_run_net"))
        elif item_id == "usb":
            box.mount(Static("Подключённые USB-накопители и разделы:"))
            box.mount(Button("Обновить список дисков", id="act_usb_refresh"))
            if shutil.which("usbtree"):
                box.mount(Button("Инспектор дерева USB (usbtree)", id="act_open_usbtree"))
            else:
                box.mount(Button("Установить usbtree (AUR / Cargo)", id="act_inst_usbtree"))
            try:
                raw = subprocess.check_output(["lsblk", "-J", "-o", "NAME,LABEL,SIZE,MOUNTPOINT,TRAN,RM,TYPE"], text=True)
                devs = json.loads(raw).get("blockdevices", [])
                found = False
                def scan_devs(nodes, parent_usb=False):
                    nonlocal found
                    for d in nodes:
                        is_usb = parent_usb or (d.get("tran") == "usb") or (d.get("rm") in (True, 1, "1"))
                        if is_usb and d.get("type") == "part":
                            found = True
                            name = d["name"]
                            lbl = d.get("label") or "Без метки"
                            sz = d.get("size") or "?"
                            mp = d.get("mountpoint")
                            status = f"Смонтирован: {mp}" if mp else "Не смонтирован"
                            box.mount(Static(f"\n[bold]/dev/{name}[/] ({lbl}, {sz}) — {status}"))
                            if mp:
                                box.mount(Button(f"Открыть /dev/{name} в Elio", id=f"act_usb_open_{name}"))
                                box.mount(Button(f"Безопасно извлечь /dev/{name}", id=f"act_usb_eject_{name}"))
                            else:
                                box.mount(Button(f"Смонтировать и открыть /dev/{name}", id=f"act_usb_mount_{name}"))
                        if "children" in d:
                            scan_devs(d["children"], is_usb)
                scan_devs(devs)
                if not found:
                    box.mount(Static("Внешние USB-накопители не обнаружены."))
            except Exception as e:
                box.mount(Static(f"Ошибка чтения дисков: {e}"))

        elif item_id == "tui_bt":
            has_hw = os.path.isdir("/sys/class/bluetooth") and len(os.listdir("/sys/class/bluetooth")) > 0
            if not has_hw:
                box.mount(Static("Физический адаптер Bluetooth на ПК не обнаружен."))
                if shutil.which("bluetui"):
                    box.mount(Button("[ Удалить лишний bluetui ]", id="act_rm_bluetui"))
            elif shutil.which("bluetui"):
                srv = subprocess.run(["systemctl", "is-active", "bluetooth"], capture_output=True, text=True).stdout.strip()
                box.mount(Static(f"Bluetooth установлен (служба: {srv}):"))
                box.mount(Button("Открыть Bluetooth (bluetui)", id="act_run_bt"))
                if srv != "active":
                    box.mount(Button("Включить службу bluetooth", id="act_srv_bt"))
                box.mount(Button("[ Удалить bluetui ]", id="act_rm_bluetui"))
            else:
                box.mount(Static("Модуль bluetui не установлен:"))
                box.mount(Button("[ Установить bluetui + bluez ]", id="act_inst_bt"))
        elif item_id == "wallpaper":
            cur_mode = s.get("wallpaper_mode", "asciieye")
            box.mount(Static(f"Режим обоев (сейчас: {cur_mode}):"))
            box.mount(Button("Отключить обои (чистый фон)", id="act_wp_none"))
            if os.path.isfile(EYE_SCRIPT):
                box.mount(Button("Живые ASCII-обои (asciieye)", id="act_wp_asciieye"))
                box.mount(Static("Символ в центре asciieye:"))
                for lbl, fname in [("Arch Linux", "arch.png"), ("Cyber Eye", "eye.png"), ("Pyramid", "pyramid.png")]:
                    if os.path.isfile(f"{DOTS}/extras/asciieye/logos/{fname}"):
                        box.mount(Button(f"Символ: {lbl}", id=f"act_eyelogo_{fname[:-4]}"))
                box.mount(Input(value=s.get("wallpaper_logo", ""), placeholder="Путь к своему .png символу", id="inp_eyelogo"))
                box.mount(Button("Применить свой символ (.png)", id="act_eyelogo_custom"))
            if shutil.which("swww"):
                box.mount(Static("Путь к своей картинке / GIF:"))
                box.mount(Input(value=s.get("wallpaper_path", ""), placeholder="/home/danil/Pictures/wall.png", id="inp_val"))
                box.mount(Button("Поставить свою картинку", id="act_wp_img"))
                box.mount(Button("[ Удалить swww ]", id="act_rm_swww"))
            else:
                box.mount(Static("Для своих картинок/GIF нужен swww:"))
                box.mount(Button("[ Установить swww (pacman) ]", id="act_inst_swww"))
        elif item_id == "autolock":
            cur_min = s.get("idle_sec", 300) // 60
            box.mount(Static(f"Автоблокировка в минутах (сейчас {cur_min}):"))
            for lbl, sec in [("Отключить (0)", 0), ("5 минут", 300), ("15 минут", 900)]:
                box.mount(Button(lbl, id=f"act_idle_{sec}"))
            box.mount(Input(value=str(cur_min), id="inp_val"))
            box.mount(Button("Установить свой таймер (мин)", id="act_idle_custom"))
        elif item_id == "power_prof":
            if shutil.which("powerprofilesctl"):
                cur_p = subprocess.run(["powerprofilesctl", "get"], capture_output=True, text=True).stdout.strip() or "неизвестно"
                box.mount(Static(f"Активный профиль: [bold]{cur_p}[/]"))
                for lbl, mode in [("Производительность (Performance)", "performance"), ("Баланс (Balanced)", "balanced"), ("Энергосбережение (Power-saver)", "power-saver")]:
                    box.mount(Button(lbl, id=f"act_pwr_{mode}"))
                box.mount(Button("[ Удалить power-profiles-daemon ]", id="act_rm_power-profiles-daemon"))
            else:
                box.mount(Static("Пакет power-profiles-daemon не установлен:"))
                box.mount(Button("[ Установить power-profiles-daemon ]", id="act_inst_pwr"))
        elif item_id == "qalc_rates":
            cur_qr = s.get("qalc_rates", "ecb")
            box.mount(Static(self.loc(f"Exchange rates source (current: {cur_qr}): / Источник курсов валют (сейчас: {cur_qr}):")))
            box.mount(Button(self.loc("ECB (Standard qalc -e) / ЕЦБ (Стандартный qalc -e)"), id="act_qrates_ecb"))
            box.mount(Button(self.loc("CBR (Central Bank of Russia) / ЦБ РФ (cbr.ru XML)"), id="act_qrates_cbr"))
        elif item_id == "city":
            box.mount(Static("Город для виджета погоды:"))
            box.mount(Input(value=s.get("city", "Yekaterinburg"), id="inp_val"))
            box.mount(Button("Сохранить город", id="act_save_city"))
        elif item_id == "tui_dash":
            box.mount(Static("Системная телеметрия и диски:"))
            box.mount(Button("Открыть sysdash", id="act_run_dash"))
        elif item_id == "git_backup":
            box.mount(Static("Сохранить все текущие настройки в Git:"))
            box.mount(Button("Сделать Git Commit (Бэкап)", id="act_git_backup"))
        elif item_id == "lock_now":
            box.mount(Static("Немедленная блокировка сессии:"))
            box.mount(Button("Заблокировать экран", id="act_lock"))
        elif item_id == "rule_new" or item_id in self.rules_cache:
            rmatch, rbody = self.rules_cache.get(item_id, ('app-id="firefox"', ""))
            box.mount(Static("Условие окна (match):"))
            box.mount(Input(value=rmatch, placeholder='app-id="firefox"', id="inp_rmatch"))
            box.mount(Static("Ширина (доля 0.5 или пиксели 900):"))
            box.mount(Input(value="", placeholder="Оставьте пустым или 0.8 / 900", id="inp_rwidth"))
            box.mount(Static("Высота (доля 0.6 или пиксели 500):"))
            box.mount(Input(value="", placeholder="Оставьте пустым или 0.6 / 500", id="inp_rheight"))
            box.mount(Static("Прозрачность окна (0.1–1.0):"))
            box.mount(Input(value="", placeholder="Например: 0.92", id="inp_rop"))
            box.mount(Button("Сохранить как Плавающее (Floating)", id="act_rsave_float"))
            box.mount(Button("Сохранить как Тайлинг (Tiled)", id="act_rsave_tile"))
            box.mount(Button("Сохранить на Весь экран (Max)", id="act_rsave_max"))
            if item_id in self.rules_cache and "rice_overrides" in item_id:
                box.mount(Button("Удалить это правило", id=f"act_rdel_{item_id}"))
        elif item_id == "bind_new" or item_id in self.binds_cache:
            bkey, bact = self.binds_cache.get(item_id, ("Mod+T", 'spawn "kitty"'))
            box.mount(Static("Комбинация клавиш (например Mod+T):"))
            box.mount(Input(value=bkey, id="inp_bkey"))
            box.mount(Static('Действие Niri (например spawn "kitty"):'))
            box.mount(Input(value=bact, id="inp_bact"))
            box.mount(Button("Сохранить комбинацию", id="act_bsave"))
            if item_id in self.binds_cache:
                box.mount(Button("Удалить пользовательский бинд", id="act_bdel"))
        box.mount(Static("", id="st_msg"))

    def write_and_apply(self, msg=""):
        p = self.cfg["palette"]
        s = self.cfg["system"]
        n = self.cfg.setdefault("niri", {})
        outs = n.setdefault("outputs", {})
        inp = n.setdefault("input", {})
        lay = n.setdefault("layout", {})
        rules = n.setdefault("rules", {})
        binds = n.setdefault("binds", {})

        lines = [
            "[palette]",
            f'bg        = "{p["bg"]}"', f'bg_alt    = "{p["bg_alt"]}"', f'border    = "{p["border"]}"',
            f'hover_bg  = "{p["hover_bg"]}"', f'fg        = "{p["fg"]}"', f'fg_bright = "{p["fg_bright"]}"',
            f'fg_dim    = "{p["fg_dim"]}"', f'danger    = "{p["danger"]}"', f'danger_bg = "{p["danger_bg"]}"',
            f'newt      = "{p.get("newt", "green")}"', "", "[system]",
            f'lang              = "{s.get("lang", "auto")}"',
            f'font              = "{s.get("font", "JetBrainsMono Nerd Font")}"',
            f'city              = "{s.get("city", "Yekaterinburg")}"',
            f'qalc_rates        = "{s.get("qalc_rates", "ecb")}"',
            f'opacity           = "{s.get("opacity", "ee")}"',
            f'calinator_theme   = "{s.get("calinator_theme", "match-omarchy")}"',
            f'animations        = {"true" if s.get("animations", True) else "false"}',
            f'idle_sec          = {s.get("idle_sec", 300)}',
            f'wallpaper_mode    = "{s.get("wallpaper_mode", "asciieye")}"',
            f'wallpaper_path    = "{s.get("wallpaper_path", "")}"',
            f'wallpaper_logo    = "{s.get("wallpaper_logo", "")}"',
        ]
        if lay:
            lines.append("\n[niri.layout]")
            for k, v in lay.items():
                lines.append(f"{k} = {v}")
        for oname, odata in outs.items():
            lines.append(f'\n[niri.outputs."{oname}"]')
            for k, v in odata.items():
                lines.append(f'{k} = "{v}"')
        if inp:
            lines.append("\n[niri.input]")
            if "mouse_speed" in inp: lines.append(f'mouse_speed = {inp["mouse_speed"]}')
            if "nat_scroll" in inp:  lines.append(f'nat_scroll  = {"true" if inp["nat_scroll"] else "false"}')
            if "kb_options" in inp:  lines.append(f'kb_options  = "{inp["kb_options"]}"')
        for rid, rdata in rules.items():
            lines.append(f'\n[niri.rules."{rid}"]')
            for k, v in rdata.items():
                if isinstance(v, bool):
                    lines.append(f'{k} = {"true" if v else "false"}')
                else:
                    lines.append(f"{k} = '{v}'")
        if binds:
            lines.append("\n[niri.binds]")
            for bk, ba in binds.items():
                lines.append(f'"{bk}" = \'{ba}\'')

        open(f"{DOTS}/theme.toml", "w", encoding="utf-8").write("\n".join(lines) + "\n")
        subprocess.run(["python3", f"{DOTS}/apply.py"], stdout=subprocess.DEVNULL)
        if "Тема" in msg or "Цвет" in msg or "Прозрачность" in msg:
            os.execv(sys.executable, [sys.executable] + sys.argv)
        async def _refresh_ui():
            if self.cur_cat in ("rules", "keybinds"):
                c_save = self.cur_cat
                self.cur_cat = ""
                await self.populate_items(c_save)
            await self.render_inspector(self.cur_item)
            if msg:
                self.query_one("#st_msg", Static).update(f"[OK] {msg}")
        self.run_worker(_refresh_ui(), exclusive=True)

    def run_pkg_task(self, cmd: str):
        async def _worker():
            proc = await asyncio.create_subprocess_exec("kitty", "--class", "tui-popup", "-e", "bash", "-c", cmd)
            await proc.wait()
            n_sec = self.cfg.setdefault("niri", {})
            r_sec = n_sec.setdefault("rules", {})
            b_sec = n_sec.setdefault("binds", {})
            if find_bin("qalc") and "qalc" in cmd:
                r_sec.setdefault("app_id__qalc_popup_", {"match": 'app-id="qalc-popup"', "floating": True, "width": "480", "height": "320"})
                b_sec.setdefault("Mod+Shift+C", 'spawn "kitty" "--class" "qalc-popup" "-e" "qalc"')
                self.write_and_apply("qalc установлен вместе с биндом Mod+Shift+C и правилом окна!")
            elif not find_bin("qalc") and ("qalc" in cmd or "libqalculate" in cmd):
                r_sec.pop("app_id__qalc_popup_", None)
                b_sec.pop("Mod+Shift+C", None)
                self.write_and_apply("qalc и его настройки (Mod+Shift+C, qalc-popup) удалены!")
            else:
                await self.render_inspector(self.cur_item)
        self.run_worker(_worker(), exclusive=True)

    async def on_button_pressed(self, ev: Button.Pressed) -> None:
        bid = ev.button.id or ""
        n = self.cfg.setdefault("niri", {})
        outs = n.setdefault("outputs", {})
        inp = n.setdefault("input", {})
        lay = n.setdefault("layout", {})
        rules = n.setdefault("rules", {})
        binds = n.setdefault("binds", {})

        if bid.startswith("act_rad_"):
            self.cfg["system"]["corner_radius"] = int(bid.split("_")[-1])
            self.write_and_apply("Corner radius updated")
        elif bid.startswith("act_shd_"):
            self.cfg["system"]["window_shadow"] = (bid.split("_")[-1] == "1")
            self.write_and_apply("Window shadow updated")
        elif bid.startswith("act_ffm_"):
            self.cfg["system"]["focus_follows_mouse"] = (bid.split("_")[-1] == "1")
            self.write_and_apply("Focus-follows-mouse updated")
        elif bid.startswith("act_apprun_"):
            app_key = bid[11:]
            city = self.cfg.get("system", {}).get("city", "auto")
            sc_arg = f'-c "{city}"' if city and city != "auto" else '-c "Yekaterinburg"'
            run_map = {
                "linecast": "linecast weather",
                "skycast": f"SkyCast {sc_arg}; echo ''; read -n 1 -s -r -p 'Press any key...'",
                "qalc": "qalc",
                "calinator": "calinator",
                "veet": "veet",
                "kew": "kew",
                "usbtree": "usbtree",
                "tuistore": "tuistore",
            }
            w_cls = "tui-wide" if app_key in ("tuistore", "usbtree", "veet", "linecast") else "tui-popup"
            subprocess.Popen(["kitty", "--class", w_cls, "-e", "bash", "-c", f"export PATH=\"$HOME/.local/bin:$HOME/.cargo/bin:$PATH\"; {run_map[app_key]}"])
        elif bid.startswith("act_appinst_"):
            app_key = bid[12:]
            gh = "https://github.com"
            smart_git = (
                'rm -rf /tmp/tui_bld && git clone --depth 1 "$REPO" /tmp/tui_bld && cd /tmp/tui_bld && '
                'mkdir -p "$HOME/.local/bin" && '
                'if [ -f Cargo.toml ]; then cargo install --path .; '
                'elif [ -f go.mod ]; then if [ -d ./cmd/vps-manager ]; then go build -o "$HOME/.local/bin/$BIN" ./cmd/vps-manager; else GOBIN="$HOME/.local/bin" go install ./...; fi; '
                'elif [ -f pyproject.toml ] || [ -f setup.py ]; then pip install --user --break-system-packages .; '
                'elif [ -f Makefile ]; then make && sudo make install; '
                'elif [ -f "$BIN" ]; then install -m 755 "$BIN" "$HOME/.local/bin/$BIN"; '
                'elif [ -f "$BIN.sh" ]; then install -m 755 "$BIN.sh" "$HOME/.local/bin/$BIN"; '
                'elif [ -f "$BIN.py" ]; then install -m 755 "$BIN.py" "$HOME/.local/bin/$BIN"; '
                'else ls -la && echo "Unknown build system"; fi; '
                'cd "$HOME" && rm -rf /tmp/tui_bld'
            )
            inst_map = {
                "linecast": ("linecast", f"pip install --user --break-system-packages git+{gh}/ashuttl/linecast.git"),
                "skycast": ("SkyCast", f"cargo install --git {gh}/prosto-chuvak/SkyCast.git"),
                "calinator": ("calinator", "(Theme Sync) yay -S --needed calinator"),
                "veet": ("veet", f'REPO="{gh}/swadhinbiswas/veet.git" BIN="veet"; {smart_git}'),
                "kew": ("kew", "(Theme Sync) yay -S --needed kew"),
                "usbtree": ("usbtree", f"yay -S --needed usbtree-bin || cargo install --git {gh}/gnomeria/usbtree.git"),
                "tuistore": ("tuistore", f'REPO="{gh}/Gheat1/tuistore.git" BIN="tuistore"; {smart_git}'),
            }
            bin_name, cmd_str = inst_map[app_key]
            self.query_one("#st_msg", Static).update(f"Installing {bin_name}...")
            proc = await asyncio.create_subprocess_exec(
                "kitty", "--class", "tui-popup", "-e", "bash", "-c",
                f'export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"; {cmd_str}; echo ""; read -n 1 -s -r -p "Press any key..."'
            )
            await proc.wait()
            await self.render_inspector(f"app_{app_key}")
            if find_bin(bin_name):
                self.query_one("#st_msg", Static).update(f"[OK] Installed {bin_name}")
            else:
                self.query_one("#st_msg", Static).update(f"[ERR] Failed to install {bin_name}")
        elif bid.startswith("act_apprm_"):
            app_key = bid[10:]
            rm_map = {
                "linecast": "pip uninstall -y --break-system-packages linecast",
                "skycast": "cargo uninstall SkyCast",
                "calinator": "sudo pacman -Rns --noconfirm calinator",
                "veet": "cargo uninstall veet",
                "kew": "sudo pacman -Rns --noconfirm kew",
                "usbtree": "sudo pacman -Rns --noconfirm usbtree-bin 2>/dev/null || cargo uninstall usbtree",
                "tuistore": "cargo uninstall tuistore",
            }
            proc = await asyncio.create_subprocess_exec(
                "kitty", "--class", "tui-popup", "-e", "bash", "-c",
                f"export PATH=\"$HOME/.local/bin:$HOME/.cargo/bin:$PATH\"; {pkg_remove_cmd(app_key)}; echo 'Removed!'; read -n 1 -s -r -p 'Press any key...'"
            )
            await proc.wait()
            await self.render_inspector(f"app_{app_key}")
            self.query_one("#st_msg", Static).update(f"[OK] Removed {app_key}")
        elif bid.startswith("act_setfont_"):
            pkg = bid[12:]
            fmap = {
                "ttf-jetbrains-mono-nerd": "JetBrainsMono Nerd Font",
                "ttf-terminus-nerd": "Terminess Nerd Font",
                "ttf-bigblueterminal-nerd": "BigBlueTerm437 Nerd Font",
            }
            fname = fmap.get(pkg, "JetBrainsMono Nerd Font")
            self.cfg["system"]["font"] = fname
            self.write_and_apply(f"Font applied: {fname}")
        elif bid == "act_font_refresh":
            await self.render_inspector("font")
        elif bid.startswith("act_instfont_"):
            pkg = bid[13:]
            fmap = {
                "ttf-jetbrains-mono-nerd": "JetBrainsMono Nerd Font",
                "ttf-terminus-nerd": "Terminess Nerd Font",
                "ttf-bigblueterminal-nerd": "BigBlueTerm437 Nerd Font",
            }
            fname = fmap.get(pkg, "JetBrainsMono Nerd Font")
            self.query_one("#st_msg", Static).update(f"Installing {pkg}...")
            proc = await asyncio.create_subprocess_exec(
                "kitty", "--class", "tui-popup", "-e", "sudo", "pacman", "-S", "--needed", pkg
            )
            await proc.wait()
            subprocess.run(["fc-cache", "-f"], stderr=subprocess.DEVNULL)
            installed_out = subprocess.run(["fc-list", ":", "family"], capture_output=True, text=True).stdout
            if fname.split()[0].lower() in installed_out.lower():
                self.cfg["system"]["font"] = fname
                self.write_and_apply(f"Installed & applied: {fname}")
            else:
                self.query_one("#st_msg", Static).update(f"[ERR] Installation cancelled or failed: {pkg}")
            await self.render_inspector("font")
        elif bid.startswith("act_lang_"):
            val = bid[9:]
            self.cfg["system"]["lang"] = val
            self.write_and_apply(self.loc(f"Language set: {val} / Язык установлен: {val}"))
            self.query_one("#hdr_cats", Static).update(self.tr("[ РАЗДЕЛЫ ]"))
            self.query_one("#hdr_items", Static).update(self.tr("[ ПАРАМЕТРЫ ]"))
            self.query_one("#hdr_insp", Static).update(self.tr("[ ИНСПЕКТОР ]"))
            lv_c = self.query_one("#lv_cats", ListView)
            for idx_c, (cid, lbl) in enumerate(CATEGORIES):
                if idx_c < len(lv_c.children):
                    lv_c.children[idx_c].query_one(Label).update(self.tr(lbl))
            self.cur_cat = ""
            await self.populate_items("system")
            is_en = (detect_lang(self.cfg.get("system", {})) == "en")
            f_map = {"h": "Back" if is_en else "Назад", "l": "Enter" if is_en else "Внутрь", "j": "Down" if is_en else "Вниз", "k": "Up" if is_en else "Вверх", "q": "Quit" if is_en else "Выход"}
            for target_b in (self._bindings, getattr(self.screen, "_bindings", None)):
                if target_b:
                    for bk, bl in f_map.items():
                        if bk in target_b.key_to_bindings:
                            target_b.key_to_bindings[bk] = [replace(b, description=bl) for b in target_b.key_to_bindings[bk]]
            self.refresh_bindings()
        elif bid == "act_upd_check":
            loc = subprocess.run(["git", "-C", DOTS, "rev-parse", "HEAD"], capture_output=True, text=True).stdout.strip()
            rem_raw = subprocess.run(["git", "-C", DOTS, "ls-remote", "origin", "HEAD"], capture_output=True, text=True).stdout.strip()
            rem = rem_raw.split()[0] if rem_raw else ""
            if not rem:
                self.query_one("#st_msg", Static).update("[ERR] No internet or remote origin")
            elif loc == rem:
                self.query_one("#st_msg", Static).update("[OK] You are on the latest version!")
            else:
                self.query_one("#st_msg", Static).update(f"[NEW] Update available ({rem[:7]})! Click Update now.")
        elif bid == "act_upd_run":
            cmd = (
                f"cd '{DOTS}' && "
                "cp -f theme.toml /tmp/theme.toml.user && "
                "git checkout -- theme.toml 2>/dev/null || true; "
                "git pull --rebase origin main && "
                "mv -f /tmp/theme.toml.user theme.toml && "
                "python3 apply.py && "
                "echo '[OK] Updated! Reopen ControlCenter (Mod+I).' ; read -n 1 -s -r -p 'Press any key...'"
            )
            subprocess.Popen(["niri", "msg", "action", "spawn", "--", "kitty", "--class", "tui-popup", "-e", "bash", "-c", cmd])
        elif bid.startswith("act_preset_"):
            name = bid[11:].replace("_", " ")
            pr = get_all_presets()[name]
            self.cfg["palette"].update({k: v for k, v in pr.items() if k != "calinator"})
            self.cfg["system"]["calinator_theme"] = pr.get("calinator", "match-omarchy")
            self.write_and_apply(f"Тема «{name}» применена!")
        elif bid == "act_savetheme":
            tname = self.query_one("#inp_new_theme", Input).value.strip()
            if tname:
                save_custom_theme(tname, self.cfg["palette"], self.cfg["system"].get("calinator_theme", "match-omarchy"))
                await self.render_inspector("presets")
                self.query_one("#st_msg", Static).update(f"[OK] Тема «{tname}» сохранена!")
            else:
                self.query_one("#st_msg", Static).update("[ERR] Введите название темы")
        elif bid.startswith("act_deltheme_"):
            tname = bid[13:].replace("_", " ")
            delete_custom_theme(tname)
            await self.render_inspector("presets")
            self.query_one("#st_msg", Static).update(f"[OK] Тема «{tname}» удалена")
        elif bid.startswith("act_color_"):
            key = bid[10:]
            val = self.query_one("#inp_val", Input).value.strip()
            if re.match(r"^#[0-9a-fA-F]{6}$", val):
                self.cfg["palette"][key] = val.lower()
                self.write_and_apply(f"Цвет {key} = {val} применён!")
            else:
                self.query_one("#st_msg", Static).update("[ERR] Нужен формат #RRGGBB")
        elif bid.startswith("act_op_"):
            raw = self.query_one("#inp_val", Input).value.strip() if bid == "act_op_custom" else bid[7:]
            try:
                pct = max(0, min(100, int(raw)))
                self.cfg["system"]["opacity"] = f"{round(pct * 255 / 100):02x}"
                self.write_and_apply(f"Прозрачность: {pct}%")
            except ValueError:
                self.query_one("#st_msg", Static).update("[ERR] Введите число от 0 до 100")
        elif bid.startswith("act_anim_"):
            on = bid.endswith("1")
            self.cfg["system"]["animations"] = on
            self.write_and_apply(f"Анимации: {'ВКЛ' if on else 'ВЫКЛ'}")
        elif bid.startswith("act_gaps_"):
            val = self.query_one("#inp_val", Input).value.strip() if bid == "act_gaps_custom" else bid[9:]
            lay["gaps"] = int(val)
            self.write_and_apply(f"Отступы окон: {val}px")
        elif bid.startswith("act_width_"):
            val = self.query_one("#inp_val", Input).value.strip() if bid == "act_width_custom" else bid[10:].replace("p", ".")
            lay["col_width"] = float(val)
            self.write_and_apply(f"Ширина окна по умолч.: {val}")
        elif bid.startswith("act_ring_"):
            val = self.query_one("#inp_val", Input).value.strip() if bid == "act_ring_custom" else bid[9:]
            lay["ring_width"] = int(val)
            self.write_and_apply(f"Толщина рамки: {val}px")
        elif bid == "act_wbtoggle_sel":
            toggle_wb_module(self.wb_sel)
            await self.render_inspector("wb_modules")
        elif bid.startswith("act_wbshow_"):
            mod = bid[11:].replace("__", "/")
            toggle_wb_module(mod)
            self.wb_sel = mod
            await self.render_inspector("wb_modules")
        elif bid.startswith("act_dispcfg_"):
            out = bid[12:]
            m_str = self.query_one("#inp_dmode", Input).value.strip()
            s_str = self.query_one("#inp_dscale", Input).value.strip() or "1.0"
            p_str = self.query_one("#inp_dpos", Input).value.strip().split()
            px, py = (p_str[0], p_str[1]) if len(p_str) >= 2 else ("0", "0")
            outs[out] = {"mode": m_str, "scale": s_str, "pos": f"x={px} y={py}"}
            self.outs = fetch_outputs()
            self.write_and_apply(f"{out}: {m_str}, scale {s_str}, pos ({px}, {py})")
        elif bid.startswith("act_mspeed_"):
            val = self.query_one("#inp_val", Input).value.strip() if bid == "act_mspeed_custom" else bid.split("_")[-1].replace("p", ".").replace("m", "-")
            inp["mouse_speed"] = max(-1.0, min(1.0, float(val)))
            self.write_and_apply(f"Скорость мыши: {inp['mouse_speed']}")
        elif bid.startswith("act_nscroll_"):
            inp["nat_scroll"] = bid.endswith("1")
            self.write_and_apply(f"Natural scroll: {'ВКЛ' if inp['nat_scroll'] else 'ВЫКЛ'}")
        elif bid.startswith("act_kbl_"):
            opt = self.query_one("#inp_val", Input).value.strip() if bid == "act_kbl_custom" else "grp:" + bid[8:]
            if opt:
                inp["kb_options"] = opt
                self.write_and_apply(f"Раскладка: {opt}")
        elif bid == "act_inst_bt":
            cmd = "sudo pacman -S --needed bluetui bluez bluez-utils && sudo systemctl enable --now bluetooth; echo 'Готово!'; read -n 1"
            self.run_pkg_task(cmd)
        elif bid == "act_inst_pwr":
            cmd = "sudo pacman -S --needed power-profiles-daemon && sudo systemctl enable --now power-profiles-daemon; echo 'Готово!'; read -n 1"
            self.run_pkg_task(cmd)
        elif bid == "act_srv_bt":
            self.run_pkg_task("sudo systemctl enable --now bluetooth; read -n 1")
        elif bid.startswith("act_inst_"):
            pkg = bid[9:]
            self.run_pkg_task(f"{pkg_install_cmd(pkg)}; echo 'Готово!'; read -n 1")
        elif bid.startswith("act_rm_"):
            pkg = bid[7:]
            self.run_pkg_task(f"sudo pacman -Rns {pkg}; echo 'Удалено!'; read -n 1")
        elif bid == "act_wp_none":
            self.cfg["system"]["wallpaper_mode"] = "none"
            subprocess.run(["pkill", "-f", "asciieye_bg.py"], stderr=subprocess.DEVNULL)
            subprocess.run(["pkill", "-x", "swww-daemon"], stderr=subprocess.DEVNULL)
            self.write_and_apply("Обои отключены")
        elif bid.startswith("act_eyelogo_"):
            lpath = self.query_one("#inp_eyelogo", Input).value.strip() if bid == "act_eyelogo_custom" else f"{DOTS}/extras/asciieye/logos/{bid[12:]}.png"
            if os.path.isfile(lpath):
                self.cfg["system"]["wallpaper_logo"] = lpath
                self.cfg["system"]["wallpaper_mode"] = "asciieye"
                self.write_and_apply("Символ asciieye обновлён!")
                subprocess.run(["pkill", "-9", "-f", "[a]sciieye_bg.py"], stderr=subprocess.DEVNULL); env = os.environ.copy(); env["LD_PRELOAD"] = "/usr/lib/libgtk4-layer-shell.so"; subprocess.Popen(["python3", EYE_SCRIPT], env=env, start_new_session=True, stdout=open("/tmp/eye.log", "w"), stderr=subprocess.STDOUT)
            else:
                self.query_one("#st_msg", Static).update("[ERR] Файл символа не найден")
        elif bid == "act_wp_asciieye":
            self.cfg["system"]["wallpaper_mode"] = "asciieye"
            self.write_and_apply("Включены живые ASCII-обои")
            subprocess.run(["pkill", "-x", "swww-daemon"], stderr=subprocess.DEVNULL); subprocess.run(["pkill", "-9", "-f", "[a]sciieye_bg.py"], stderr=subprocess.DEVNULL); env = os.environ.copy(); env["LD_PRELOAD"] = "/usr/lib/libgtk4-layer-shell.so"; subprocess.Popen(["python3", EYE_SCRIPT], env=env, start_new_session=True, stdout=open("/tmp/eye.log", "w"), stderr=subprocess.STDOUT)
        elif bid == "act_wp_img":
            wpath = self.query_one("#inp_val", Input).value.strip()
            if os.path.isfile(wpath):
                self.cfg["system"]["wallpaper_mode"] = "image"
                self.cfg["system"]["wallpaper_path"] = wpath
                subprocess.run(["pkill", "-f", "asciieye_bg.py"], stderr=subprocess.DEVNULL)
                subprocess.Popen(["niri", "msg", "action", "spawn", "--", "bash", "-c", f"pgrep -x swww-daemon || swww-daemon & sleep 0.3 && swww img '{wpath}'"])
                self.write_and_apply("Свои обои установлены!")
            else:
                self.query_one("#st_msg", Static).update("[ERR] Файл не найден")
        elif bid.startswith("act_idle_"):
            sec = max(0, int(self.query_one("#inp_val", Input).value.strip())) * 60 if bid == "act_idle_custom" else int(bid[9:])
            self.cfg["system"]["idle_sec"] = sec
            subprocess.run(["pkill", "-x", "swayidle"], stderr=subprocess.DEVNULL)
            if sec > 0:
                subprocess.Popen(["niri", "msg", "action", "spawn", "--", "swayidle", "-w", "timeout", str(sec), LOCK_SCRIPT, "before-sleep", LOCK_SCRIPT])
            self.write_and_apply(f"Автоблокировка: {sec // 60} мин")
        elif bid.startswith("act_pwr_"):
            mode = bid[8:]
            subprocess.run(["powerprofilesctl", "set", mode], stderr=subprocess.DEVNULL)
            await self.render_inspector(self.cur_item)
            self.query_one("#st_msg", Static).update(f"[OK] Профиль питания: {mode}")
        elif bid.startswith("act_qrates_"):
            val = bid.split("_")[-1]
            self.cfg["system"]["qalc_rates"] = val
            if val == "cbr":
                subprocess.Popen(["python3", f"{DOTS}/scripts/update-qalc-rates.py"])
            self.write_and_apply(self.loc(f"Rates source: {val.upper()} / Источник курсов: {val.upper()}"))
        elif bid == "act_save_city":
            city = self.query_one("#inp_val", Input).value.strip()
            if city:
                self.cfg["system"]["city"] = city
                self.write_and_apply(f"Город обновлён: {city}")
        elif bid == "act_git_backup":
            res = subprocess.run(["bash", "-c", f"cd {DOTS} && git add . && git commit -m 'Backup via ControlCenter'"], capture_output=True, text=True)
            self.query_one("#st_msg", Static).update("[OK] Снимок сохранён в Git!" if res.returncode == 0 else "[INFO] Нет новых изменений для коммита")
        elif bid.startswith("act_rsave_"):
            rmatch = self.query_one("#inp_rmatch", Input).value.strip()
            rwidth = self.query_one("#inp_rwidth", Input).value.strip()
            rheight = self.query_one("#inp_rheight", Input).value.strip()
            rop = self.query_one("#inp_rop", Input).value.strip()
            if rmatch:
                if "=" not in rmatch:
                    rmatch = f'app-id="{rmatch}"'
                rid = re.sub(r'[^a-zA-Z0-9]', '_', rmatch)
                rdata = {"match": rmatch}
                if bid.endswith("float"): rdata["floating"] = True
                elif bid.endswith("tile"): rdata["floating"] = False
                elif bid.endswith("max"): rdata["maximized"] = True
                if rwidth: rdata["width"] = rwidth
                if rheight: rdata["height"] = rheight
                if rop: rdata["opacity"] = rop
                rules[rid] = rdata
                self.write_and_apply(f"Правило для {rmatch} сохранено!")
        elif bid.startswith("act_rdel_"):
            rid = bid[9:]
            rules.pop(rid, None)
            self.write_and_apply("Правило удалено")
        elif bid == "act_bsave":
            bk = self.query_one("#inp_bkey", Input).value.strip()
            ba = self.query_one("#inp_bact", Input).value.strip()
            if bk and ba:
                binds[bk] = ba
                self.write_and_apply(f"Бинд {bk} сохранён!")
        elif bid == "act_bdel":
            bk = self.query_one("#inp_bkey", Input).value.strip()
            binds.pop(bk, None)
            self.write_and_apply(f"Пользовательский бинд {bk} удалён")
        elif bid == "act_run_audio":
            subprocess.Popen(["kitty", "--class", "tui-popup", "-e", "wiremix", "-v", "output"])
        elif bid == "act_aur_wlctl":
            self.query_one("#st_msg", Static).update("Installing wlctl via yay/paru...")
            cmd = "if command -v yay >/dev/null; then {pkg_install_cmd('wlctl')} || {pkg_install_cmd('wlctl')}; elif command -v paru >/dev/null; then paru -S --needed wlctl-bin || {pkg_install_cmd('wlctl')}; elif command -v cargo >/dev/null; then cargo install wlctl; else echo 'Установите yay или paru'; read -n 1 -s -r; fi"
            proc = await asyncio.create_subprocess_exec("kitty", "--class", "tui-popup", "-e", "bash", "-c", cmd)
            await proc.wait()
            if shutil.which("wlctl"):
                self.query_one("#st_msg", Static).update("[OK] wlctl установлен!")
            else:
                self.query_one("#st_msg", Static).update("[ERR] Установка wlctl не завершена")
            await self.render_inspector("tui_net")
        elif bid in ("act_run_net", "act_run_nmtui"):
            import glob
            has_wifi = len(glob.glob("/sys/class/net/*/wireless")) > 0
            if bid == "act_run_net" and has_wifi and shutil.which("wlctl"):
                subprocess.Popen(["kitty", "--class", "tui-popup", "-e", "wlctl"])
            else:
                c = self.cfg.get("palette", {}).get("newt", "green")
                nc = f"root={c},black;window={c},black;border=black,black;shadow=black,black;title={c},black;button={c},black;actbutton=black,{c};listbox={c},black;actlistbox=black,{c};actsellistbox=black,{c};textbox={c},black;acttextbox={c},black;entry={c},black;label={c},black;checkbox={c},black;actcheckbox=black,{c}"
                subprocess.Popen(["kitty", "--class", "tui-popup", "-e", "env", f"NEWT_COLORS={nc}", "nmtui"])
        elif bid == "act_open_usbtree":
            subprocess.Popen(["niri", "msg", "action", "spawn", "--", "kitty", "--class", "tui-popup", "-e", "usbtree"])
        elif bid == "act_inst_usbtree":
            cmd = "if command -v yay >/dev/null; then yay -S --needed usbtree || yay -S --needed usbtree-bin; elif command -v paru >/dev/null; then paru -S --needed usbtree || paru -S --needed usbtree-bin; elif command -v cargo >/dev/null; then cargo install --git https://github.com; else echo 'Установите yay/paru или cargo'; fi; read -n 1 -s -r -p 'Готово. Нажмите любую клавишу...'"
            subprocess.Popen(["niri", "msg", "action", "spawn", "--", "kitty", "--class", "tui-popup", "-e", "bash", "-c", cmd])
        elif bid == "act_usb_refresh":
            await self.render_inspector("usb")
        elif bid.startswith("act_usb_mount_") or bid.startswith("act_usb_open_"):
            dev = bid.split("_")[-1]
            res = subprocess.run(["udisksctl", "mount", "-b", f"/dev/{dev}"], capture_output=True, text=True)
            mp = None
            raw = subprocess.check_output(["lsblk", "-J", "-o", "NAME,MOUNTPOINT"], text=True)
            for d in json.loads(raw).get("blockdevices", []):
                for c in d.get("children", [d]):
                    if c.get("name") == dev and c.get("mountpoint"):
                        mp = c["mountpoint"]
            if mp:
                subprocess.Popen(["niri", "msg", "action", "spawn", "--", "kitty", "-e", "elio", mp])
                await self.render_inspector("usb")
                self.query_one("#st_msg", Static).update(f"[OK] Открыто: {mp}")
            else:
                self.query_one("#st_msg", Static).update(f"[ERR] {res.stderr.strip() or 'Не удалось смонтировать'}")
        elif bid.startswith("act_usb_eject_"):
            dev = bid.split("_")[-1]
            subprocess.run(["udisksctl", "unmount", "-b", f"/dev/{dev}"], stderr=subprocess.DEVNULL)
            disk = dev.rstrip("0123456789")
            subprocess.run(["udisksctl", "power-off", "-b", f"/dev/{disk}"], stderr=subprocess.DEVNULL)
            await self.render_inspector("usb")
            self.query_one("#st_msg", Static).update(f"[OK] Устройство /dev/{dev} безопасно извлечено!")

        elif bid == "act_run_bt":
            subprocess.Popen(["kitty", "--class", "tui-popup", "-e", "bluetui"])
        elif bid == "act_run_dash":
            subprocess.Popen(["kitty", "--class", "tui-dash", "-e", f"{DOTS}/config/waybar/sysdash.py"])
        elif bid == "act_lock":
            subprocess.Popen(["niri", "msg", "action", "spawn", "--", LOCK_SCRIPT])

if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--cat", default="visual")
    args = parser.parse_args()
    ControlCenter(start_cat=args.cat).run()
