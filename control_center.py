#!/usr/bin/env python3
import argparse, json, os, re, shutil, subprocess, tomllib
from textual.app import App, ComposeResult
from textual.containers import Horizontal, Vertical, VerticalScroll
from textual.widgets import Button, Footer, Header, Input, Label, ListItem, ListView, Static

HOME = os.path.expanduser("~")
DOTS = f"{HOME}/dotfiles"
NIRI_CFG = f"{DOTS}/config/niri/config.kdl"
OVER_CFG = f"{DOTS}/config/niri/rice-overrides.kdl"
EYE_SCRIPT = f"{HOME}/.config/quickshell/asciieye_bg.py"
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

CATEGORIES = [
    ("visual", "1. Визуал и Темы"),
    ("displays", "2. Дисплеи"),
    ("devices", "3. Устройства"),
    ("system", "4. Система"),
    ("rules", "5. Правила окон"),
    ("keybinds", "6. Горячие клавиши"),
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
        ("tui_net", "Сеть и Wi-Fi (nmtui)"),
        ("tui_bt", "Bluetooth (bluetui)"),
    ],
    "system": [
        ("wallpaper", "Обои рабочего стола"),
        ("autolock", "Автоблокировка экрана"),
        ("power_prof", "Профиль питания"),
        ("city", "Город погоды"),
        ("tui_dash", "Монитор ресурсов (sysdash)"),
        ("git_backup", "Бэкап в Git (dotfiles)"),
        ("lock_now", "Заблокировать сейчас"),
    ]
}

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

class YaziControlCenter(App):
    BINDINGS = [
        ("h", "col_left", "Назад (h)"),
        ("escape", "col_left", "Назад (Esc)"),
        ("left", "col_left", "Назад"),
        ("l", "col_right", "Внутрь (l)"),
        ("right", "col_right", "Внутрь"),
        ("j", "move_down", "Вниз"),
        ("k", "move_up", "Вверх"),
        ("q", "quit", "Выход"),
    ]

    def __init__(self, start_cat="visual"):
        super().__init__()
        self.cfg = load_cfg()
        self.outs = fetch_outputs()
        self.start_cat = start_cat
        self.cur_cat = ""
        self.cur_item = ""
        self.rules_cache = {}
        self.binds_cache = {}
        p = self.cfg.get("palette", PRESETS["Matrix Phosphor"])
        self.CSS = "\n".join([
            f"Screen {{ background: {p['bg']}; color: {p['fg']}; }}",
            f"Header, Footer {{ background: {p['bg_alt']}; color: {p['fg_bright']}; }}",
            f"Footer > .footer--key {{ background: {p['hover_bg']}; color: {p['fg_bright']}; }}",
            "#cols { height: 1fr; padding: 1; }",
            f".col {{ border: solid {p['border']}; background: {p['bg_alt']}; margin-right: 1; padding: 0 1; }}",
            "#col_cats { width: 27%; }",
            "#col_items { width: 33%; }",
            "#col_edit { width: 40%; margin-right: 0; padding: 1 2; }",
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
        ])

    def compose(self) -> ComposeResult:
        yield Header(show_clock=True)
        with Horizontal(id="cols"):
            with Vertical(id="col_cats", classes="col"):
                yield Static("[ РАЗДЕЛЫ ]", classes="col-title")
                yield ListView(*[ListItem(Label(lbl), id=f"cat_{cid}") for cid, lbl in CATEGORIES], id="lv_cats")
            with Vertical(id="col_items", classes="col"):
                yield Static("[ ПАРАМЕТРЫ ]", classes="col-title")
                yield ListView(id="lv_items")
            with Vertical(id="col_edit", classes="col"):
                yield Static("[ ИНСПЕКТОР ]", classes="col-title")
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
            await lv.append(ListItem(Label(lbl), id=f"itm_{iid}"))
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

    def action_col_left(self):
        if self.focused and self.focused.id not in ("lv_cats", "lv_items"):
            self.query_one("#lv_items", ListView).focus()
        elif self.focused and self.focused.id == "lv_items":
            self.query_one("#lv_cats", ListView).focus()

    def action_col_right(self):
        if isinstance(self.focused, Input):
            return
        if self.focused and self.focused.id == "lv_cats":
            self.query_one("#lv_items", ListView).focus()
        elif self.focused and self.focused.id == "lv_items":
            btns = self.query("#inspector_body Button, #inspector_body Input")
            if btns:
                btns.first().focus()

    def action_move_down(self):
        if isinstance(self.focused, ListView):
            self.focused.action_cursor_down()
        else:
            self.screen.focus_next("#inspector_body Button, #inspector_body Input")

    def action_move_up(self):
        if isinstance(self.focused, ListView):
            self.focused.action_cursor_up()
        else:
            self.screen.focus_previous("#inspector_body Button, #inspector_body Input")

    def on_key(self, event) -> None:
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

        if item_id == "presets":
            box.mount(Label("Готовые цветовые схемы:"))
            for name in PRESETS:
                box.mount(Button(name, id=f"act_preset_{name.replace(' ', '_')}"))
        elif item_id.startswith("c_"):
            key = item_id[2:]
            cur_val = p.get(key, "#7fdf7f")
            box.mount(Label(f"Цвет '{key}' (#RRGGBB):"))
            box.mount(Static(f"Текущий: [{cur_val}]██████ {cur_val}[/]", classes="preview-box"))
            box.mount(Input(value=cur_val, id="inp_val"))
            box.mount(Button("Применить цвет", id=f"act_color_{key}"))
        elif item_id == "opacity":
            try:
                cur_pct = round(int(s.get("opacity", "ee"), 16) * 100 / 255)
            except Exception:
                cur_pct = 93
            box.mount(Label(f"Прозрачность окон (0–100%, сейчас {cur_pct}%):"))
            for lbl, val in [("100% (Плотный)", "100"), ("93% (Стандарт)", "93"), ("85% (Полупрозрачный)", "85")]:
                box.mount(Button(lbl, id=f"act_op_{val}"))
            box.mount(Input(value=str(cur_pct), placeholder="Число 0..100", id="inp_val"))
            box.mount(Button("Применить свой %", id="act_op_custom"))
        elif item_id == "animations":
            state = "ВКЛЮЧЕНЫ" if s.get("animations", True) else "ОТКЛЮЧЕНЫ"
            box.mount(Label(f"Анимации Niri сейчас: {state}"))
            box.mount(Button("Включить анимации", id="act_anim_1"))
            box.mount(Button("Отключить анимации", id="act_anim_0"))
        elif item_id == "lay_gaps":
            cur_g = str(lay.get("gaps", 8))
            box.mount(Label(f"Отступы между окнами в px (сейчас {cur_g}):"))
            for val in ["0", "6", "12", "18"]:
                box.mount(Button(f"{val} px", id=f"act_gaps_{val}"))
            box.mount(Input(value=cur_g, placeholder="Число пикселей", id="inp_val"))
            box.mount(Button("Применить отступ", id="act_gaps_custom"))
        elif item_id == "lay_width":
            cur_w = str(lay.get("col_width", 0.5))
            box.mount(Label(f"Ширина нового окна (доля 0.1–1.0, сейчас {cur_w}):"))
            for lbl, val in [("Половина экрана (0.5)", "0.5"), ("Две трети (0.67)", "0.67"), ("Широкое (0.85)", "0.85"), ("На всю ширину (1.0)", "1.0")]:
                box.mount(Button(lbl, id=f"act_width_{val.replace('.', 'p')}"))
            box.mount(Input(value=cur_w, placeholder="Например: 0.75", id="inp_val"))
            box.mount(Button("Применить ширину", id="act_width_custom"))
        elif item_id == "lay_ring":
            cur_r = str(lay.get("ring_width", 1))
            box.mount(Label(f"Толщина рамки активного окна (0 = выкл, сейчас {cur_r}px):"))
            for lbl, val in [("Выключить рамку (0px)", "0"), ("Тонкая TUI (1px)", "1"), ("Средняя (2px)", "2"), ("Толстая (3px)", "3")]:
                box.mount(Button(lbl, id=f"act_ring_{val}"))
            box.mount(Input(value=cur_r, placeholder="Толщина в px", id="inp_val"))
            box.mount(Button("Применить толщину", id="act_ring_custom"))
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
            box.mount(Label(f"[ Монитор {out} ]"))
            box.mount(Label("1. Разрешение и частота:"))
            box.mount(Input(value=cur_mode, id="inp_dmode"))
            box.mount(Label("2. Масштаб (Scale):"))
            box.mount(Input(value=cur_scale, id="inp_dscale"))
            box.mount(Label("3. Позиция (X Y через пробел):"))
            box.mount(Input(value=cur_pos, id="inp_dpos"))
            box.mount(Button(f"Применить для {out}", id=f"act_dispcfg_{out}"))
        elif item_id == "mouse_speed":
            box.mount(Label("Скорость мыши (-1.0 до +1.0):"))
            for lbl, key, val in [("Медленно (-0.5)", "slow", "-0.5"), ("Стандарт (0.0)", "norm", "0.0"), ("Быстро (+0.4)", "fast", "0.4")]:
                box.mount(Button(lbl, id=f"act_mspeed_{key}_{val.replace('.', 'p').replace('-', 'm')}"))
            box.mount(Input(value="0.0", placeholder="Например: 0.25", id="inp_val"))
            box.mount(Button("Применить своё значение", id="act_mspeed_custom"))
        elif item_id == "nat_scroll":
            box.mount(Label("Направление прокрутки колёсика:"))
            box.mount(Button("Обычная прокрутка", id="act_nscroll_0"))
            box.mount(Button("Естественная (Natural Scroll)", id="act_nscroll_1"))
        elif item_id == "kb_layout":
            box.mount(Label("XKB-опции смены раскладки:"))
            for lbl, val in [("Alt + Shift", "alt_shift_toggle"), ("Win + Space", "win_space_toggle"), ("Caps Lock", "caps_toggle")]:
                box.mount(Button(lbl, id=f"act_kbl_{val}"))
            box.mount(Input(value="grp:alt_shift_toggle", id="inp_val"))
            box.mount(Button("Применить XKB-строку", id="act_kbl_custom"))
        elif item_id == "tui_audio":
            box.mount(Label("Управление громкостью:"))
            box.mount(Button("Открыть микшер (wiremix)", id="act_run_audio"))
        elif item_id == "tui_net":
            box.mount(Label("Управление Wi-Fi и Ethernet:"))
            box.mount(Button("Открыть сеть (nmtui)", id="act_run_net"))
        elif item_id == "tui_bt":
            if shutil.which("bluetui"):
                box.mount(Label("Bluetooth-менеджер установлен:"))
                box.mount(Button("Открыть Bluetooth (bluetui)", id="act_run_bt"))
            else:
                box.mount(Label("Модуль bluetui не установлен (без bloatware):"))
                box.mount(Button("[ Установить bluetui (pacman) ]", id="act_inst_bluetui"))
        elif item_id == "wallpaper":
            cur_mode = s.get("wallpaper_mode", "asciieye")
            box.mount(Label(f"Режим обоев (сейчас: {cur_mode}):"))
            box.mount(Button("Отключить обои (чистый фон)", id="act_wp_none"))
            if os.path.isfile(EYE_SCRIPT):
                box.mount(Button("Живые ASCII-обои (asciieye)", id="act_wp_asciieye"))
            if shutil.which("swww"):
                box.mount(Label("Путь к своей картинке / GIF:"))
                box.mount(Input(value=s.get("wallpaper_path", ""), placeholder="/home/danil/Pictures/wall.png", id="inp_val"))
                box.mount(Button("Поставить свою картинку", id="act_wp_img"))
            else:
                box.mount(Label("Для своих картинок/GIF нужен swww:"))
                box.mount(Button("[ Установить swww (pacman) ]", id="act_inst_swww"))
        elif item_id == "autolock":
            cur_min = s.get("idle_sec", 300) // 60
            box.mount(Label(f"Автоблокировка в минутах (сейчас {cur_min}):"))
            for lbl, sec in [("Отключить (0)", 0), ("5 минут", 300), ("15 минут", 900)]:
                box.mount(Button(lbl, id=f"act_idle_{sec}"))
            box.mount(Input(value=str(cur_min), id="inp_val"))
            box.mount(Button("Установить свой таймер (мин)", id="act_idle_custom"))
        elif item_id == "power_prof":
            if shutil.which("powerprofilesctl"):
                box.mount(Label("Профиль энергопотребления:"))
                for lbl, mode in [("Производительность (Performance)", "performance"), ("Баланс (Balanced)", "balanced"), ("Энергосбережение (Power-saver)", "power-saver")]:
                    box.mount(Button(lbl, id=f"act_pwr_{mode}"))
            else:
                box.mount(Label("Пакет power-profiles-daemon не установлен:"))
                box.mount(Button("[ Установить power-profiles-daemon ]", id="act_inst_power-profiles-daemon"))
        elif item_id == "city":
            box.mount(Label("Город для виджета погоды:"))
            box.mount(Input(value=s.get("city", "Yekaterinburg"), id="inp_val"))
            box.mount(Button("Сохранить город", id="act_save_city"))
        elif item_id == "tui_dash":
            box.mount(Label("Системная телеметрия и диски:"))
            box.mount(Button("Открыть sysdash", id="act_run_dash"))
        elif item_id == "git_backup":
            box.mount(Label("Сохранить все текущие настройки в Git:"))
            box.mount(Button("Сделать Git Commit (Бэкап)", id="act_git_backup"))
        elif item_id == "lock_now":
            box.mount(Label("Немедленная блокировка сессии:"))
            box.mount(Button("Заблокировать экран", id="act_lock"))
        elif item_id == "rule_new" or item_id in self.rules_cache:
            rmatch, rbody = self.rules_cache.get(item_id, ('app-id="firefox"', ""))
            box.mount(Label("Условие окна (match):"))
            box.mount(Input(value=rmatch, placeholder='app-id="firefox"', id="inp_rmatch"))
            box.mount(Label("Ширина (доля 0.5 или пиксели 900):"))
            box.mount(Input(value="", placeholder="Оставьте пустым или 0.8 / 900", id="inp_rwidth"))
            box.mount(Label("Прозрачность окна (0.1–1.0):"))
            box.mount(Input(value="", placeholder="Например: 0.92", id="inp_rop"))
            box.mount(Button("Сохранить как Плавающее (Floating)", id="act_rsave_float"))
            box.mount(Button("Сохранить как Тайлинг (Tiled)", id="act_rsave_tile"))
            box.mount(Button("Сохранить на Весь экран (Max)", id="act_rsave_max"))
            if item_id in self.rules_cache and "rice_overrides" in item_id:
                box.mount(Button("Удалить это правило", id=f"act_rdel_{item_id}"))
        elif item_id == "bind_new" or item_id in self.binds_cache:
            bkey, bact = self.binds_cache.get(item_id, ("Mod+T", 'spawn "kitty"'))
            box.mount(Label("Комбинация клавиш (например Mod+T):"))
            box.mount(Input(value=bkey, id="inp_bkey"))
            box.mount(Label('Действие Niri (например spawn "kitty"):'))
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
            f'font              = "{s.get("font", "JetBrainsMono Nerd Font")}"',
            f'city              = "{s.get("city", "Yekaterinburg")}"',
            f'opacity           = "{s.get("opacity", "ee")}"',
            f'calinator_theme   = "{s.get("calinator_theme", "match-omarchy")}"',
            f'animations        = {"true" if s.get("animations", True) else "false"}',
            f'idle_sec          = {s.get("idle_sec", 300)}',
            f'wallpaper_mode    = "{s.get("wallpaper_mode", "asciieye")}"',
            f'wallpaper_path    = "{s.get("wallpaper_path", "")}"',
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
                    lines.append(f'{k} = "{v}"')
        if binds:
            lines.append("\n[niri.binds]")
            for bk, ba in binds.items():
                lines.append(f'"{bk}" = \'{ba}\'')

        open(f"{DOTS}/theme.toml", "w", encoding="utf-8").write("\n".join(lines) + "\n")
        subprocess.run(["python3", f"{DOTS}/apply.py"], stdout=subprocess.DEVNULL)
        if msg:
            self.query_one("#st_msg", Static).update(f"[OK] {msg}")

    def on_button_pressed(self, ev: Button.Pressed) -> None:
        bid = ev.button.id or ""
        n = self.cfg.setdefault("niri", {})
        outs = n.setdefault("outputs", {})
        inp = n.setdefault("input", {})
        lay = n.setdefault("layout", {})
        rules = n.setdefault("rules", {})
        binds = n.setdefault("binds", {})

        if bid.startswith("act_preset_"):
            name = bid[11:].replace("_", " ")
            pr = PRESETS[name]
            self.cfg["palette"].update({k: v for k, v in pr.items() if k != "calinator"})
            self.cfg["system"]["calinator_theme"] = pr["calinator"]
            self.write_and_apply(f"Тема «{name}» применена! Переоткройте окно (Mod+I).")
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
        elif bid.startswith("act_inst_"):
            pkg = bid[9:]
            subprocess.Popen(["kitty", "--class", "tui-popup", "-e", "bash", "-c", f"sudo pacman -S {pkg}; echo 'Готово! Переоткройте ControlCenter.'; read -n 1"])
        elif bid == "act_wp_none":
            self.cfg["system"]["wallpaper_mode"] = "none"
            subprocess.run(["pkill", "-f", "asciieye_bg.py"], stderr=subprocess.DEVNULL)
            subprocess.run(["pkill", "-x", "swww-daemon"], stderr=subprocess.DEVNULL)
            self.write_and_apply("Обои отключены")
        elif bid == "act_wp_asciieye":
            self.cfg["system"]["wallpaper_mode"] = "asciieye"
            subprocess.run(["pkill", "-x", "swww-daemon"], stderr=subprocess.DEVNULL)
            subprocess.run(["pkill", "-f", "asciieye_bg.py"], stderr=subprocess.DEVNULL)
            subprocess.Popen(["niri", "msg", "action", "spawn", "--", "env", "LD_PRELOAD=/usr/lib/libgtk4-layer-shell.so", "python", EYE_SCRIPT])
            self.write_and_apply("Включены живые ASCII-обои")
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
            self.query_one("#st_msg", Static).update(f"[OK] Профиль питания: {mode}")
        elif bid == "act_save_city":
            city = self.query_one("#inp_val", Input).value.strip()
            if city:
                self.cfg["system"]["city"] = city
                self.write_and_apply(f"Город обновлён: {city}")
        elif bid == "act_git_backup":
            res = subprocess.run(["bash", "-c", f"cd {DOTS} && git add . && git commit -m 'Backup via YaziControlCenter'"], capture_output=True, text=True)
            self.query_one("#st_msg", Static).update("[OK] Снимок сохранён в Git!" if res.returncode == 0 else "[INFO] Нет новых изменений для коммита")
        elif bid.startswith("act_rsave_"):
            rmatch = self.query_one("#inp_rmatch", Input).value.strip()
            rwidth = self.query_one("#inp_rwidth", Input).value.strip()
            rop = self.query_one("#inp_rop", Input).value.strip()
            if rmatch:
                rid = re.sub(r'[^a-zA-Z0-9]', '_', rmatch)
                rdata = {"match": rmatch}
                if bid.endswith("float"): rdata["floating"] = True
                elif bid.endswith("tile"): rdata["floating"] = False
                elif bid.endswith("max"): rdata["maximized"] = True
                if rwidth: rdata["width"] = rwidth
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
        elif bid == "act_run_net":
            c = self.cfg.get("palette", {}).get("newt", "green")
            nc = f"root={c},black;window={c},black;border=black,black;shadow=black,black;title={c},black;button={c},black;actbutton=black,{c};listbox={c},black;actlistbox=black,{c};actsellistbox=black,{c};textbox={c},black;acttextbox={c},black;entry={c},black;label={c},black;checkbox={c},black;actcheckbox=black,{c}"
            subprocess.Popen(["kitty", "--class", "tui-popup", "-e", "env", f"NEWT_COLORS={nc}", "nmtui-connect"])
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
    YaziControlCenter(start_cat=args.cat).run()
