# Matrix TUI Dotfiles (Arch Linux + Niri)

Минималистичный фосфорно-зелёный TUI-райс для Wayland-композитора **Niri** с централизованным управлением палитрой.

## Компоненты
- **WM:** Niri (Wayland)
- **Панель:** Waybar + интерактивные TUI-окна (`wiremix`, `nmtui`, `btm`, `nvtop`, `calinator`) + кастомный дашборд `sysdash.py`
- **Блокировка экрана:** `gtklock` с живой телеметрией и `fastfetch`-карточкой
- **Лаунчер и меню:** `fuzzel` (меню питания `PWR` с защитой от случайного нажатия и история уведомлений `NTF`)
- **Уведомления:** `mako`
- **Файловый менеджер и терминал:** `yazi`, `kitty`, `fish`

## Быстрая установка
```bash
git clone https://github.com ~/dotfiles
cd ~/dotfiles
./install.sh
python3 apply.py
```

## Смена цветовой схемы
Отредактируйте `theme.toml` (или введите `rice-edit` в Fish) и примените изменения командой `rice-apply`.
