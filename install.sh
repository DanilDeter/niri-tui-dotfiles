#!/usr/bin/env bash
set -e

DOTS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "=== Установка Niri TUI Rice ==="

# 1. Установка базовых пакетов из официальных репозиториев Arch Linux
CORE_PKGS=(
    niri waybar kitty yazi fuzzel mako gtklock swayidle
    python python-textual ttf-jetbrains-mono-nerd
    qt5ct qt6ct vim neovim brightnessctl pamixer playerctl
    networkmanager xdg-desktop-portal xdg-desktop-portal-gtk
)
echo "[1/5] Установка базовых пакетов (pacman)..."
sudo pacman -S --needed --noconfirm "${CORE_PKGS[@]}"

# 2. Установка AUR-утилит (wiremix, calinator, termfilechooser) при наличии yay/paru
AUR_HELPER=$(command -v yay || command -v paru || true)
if [ -n "$AUR_HELPER" ]; then
    echo "[2/5] Установка TUI-утилит из AUR ($AUR_HELPER)..."
    $AUR_HELPER -S --needed --noconfirm wiremix calinator xdg-desktop-portal-termfilechooser-git || true
else
    echo "[!] AUR-хелпер (yay/paru) не найден. Установите wiremix, calinator и xdg-desktop-portal-termfilechooser-git вручную."
fi

# 3. Опциональные модули (без навязывания bloatware)
read -rp "Включить живые ASCII-обои (asciieye) по умолчанию? [y/N]: " ans_eye
if [[ "$ans_eye" =~ ^[Yy]$ ]]; then
    sudo pacman -S --needed --noconfirm python-gobject gtk4-layer-shell webkitgtk-6.0
    sed -i 's/wallpaper_mode.*/wallpaper_mode = "asciieye"/' "$DOTS/theme.toml"
else
    sed -i 's/wallpaper_mode.*/wallpaper_mode = "none"/' "$DOTS/theme.toml"
fi

# 4. Создание символических ссылок
echo "[3/5] Привязка конфигураций (~/.config)..."
mkdir -p ~/.config ~/.vim ~/.config/nvim
CONFIG_DIRS=(niri waybar kitty yazi fuzzel mako gtklock qt5ct qt6ct xdg-desktop-portal-termfilechooser fish)
for dir in "${CONFIG_DIRS[@]}"; do
    if [ -d "$DOTS/config/$dir" ]; then
        rm -rf "$HOME/.config/$dir"
        ln -s "$DOTS/config/$dir" "$HOME/.config/$dir"
    fi
done

ln -sf "$DOTS/config/vim/vimrc" "$HOME/.vimrc"
ln -sfn "$DOTS/config/vim/colors" "$HOME/.vim/colors"
ln -sf "$DOTS/config/nvim/init.lua" "$HOME/.config/nvim/init.lua"
ln -sfn "$DOTS/config/vim/colors" "$HOME/.config/nvim/colors"


# Автоподключение темы system24 для Vesktop
mkdir -p "$HOME/.config/vesktop/themes" "$HOME/.config/vesktop/settings"
ln -sf "$DOTS/config/vesktop/themes/system24.theme.css" "$HOME/.config/vesktop/themes/system24.theme.css"
python3 -c '
import json, os
p = os.path.expanduser("~/.config/vesktop/settings/settings.json")
d = json.load(open(p)) if os.path.isfile(p) else {}
t = d.setdefault("enabledThemes", [])
if "system24.theme.css" not in t: t.append("system24.theme.css")
json.dump(d, open(p, "w"), indent=4)
'

# 5. Права на выполнение и применение единой темы
echo "[4/5] Применение палитры (apply.py)..."
chmod +x "$DOTS/apply.py" "$DOTS/control_center.py"
find "$DOTS/config" -type f \( -name "*.sh" -o -name "*.py" \) -exec chmod +x {} +
python3 "$DOTS/apply.py"

echo "[5/5] Установка завершена! Перезапустите сессию Niri (Mod+Shift+E)."
