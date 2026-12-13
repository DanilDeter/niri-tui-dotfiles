#!/usr/bin/env bash
set -e

DOTS_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
CONFIG_SRC="$DOTS_DIR/config"
CONFIG_DST="$HOME/.config"

DIRS=("waybar" "gtklock" "mako" "fuzzel" "calinator" "niri" "fish" "kitty" "yazi")

mkdir -p "$CONFIG_SRC" "$CONFIG_DST"

for dir in "${DIRS[@]}"; do
    # Если папка уже есть в ~/.config и это не симлинк — переносим её в dotfiles (первичная миграция)
    if [ -d "$CONFIG_DST/$dir" ] && [ ! -L "$CONFIG_DST/$dir" ]; then
        echo "[MIGRATE] Переносим ~/.config/$dir -> dotfiles/config/$dir"
        mv "$CONFIG_DST/$dir" "$CONFIG_SRC/$dir"
    fi

    # Создаём символическую ссылку, если папка есть в репозитории
    if [ -d "$CONFIG_SRC/$dir" ]; then
        rm -rf "$CONFIG_DST/$dir"
        ln -s "$CONFIG_SRC/$dir" "$CONFIG_DST/$dir"
        echo "[LINK] ~/.config/$dir -> $CONFIG_SRC/$dir"
    fi
done

# Исправляем жёстко вписанный путь /home/danil на текущий $HOME пользователя
find "$CONFIG_SRC" -type f \( -name "*.sh" -o -name "*.py" -o -name "*.jsonc" -o -name "*.ini" -o -name "*.kdl" \) \
    -exec sed -i "s|/home/danil|$HOME|g" {} +

chmod +x "$CONFIG_SRC"/waybar/*.sh "$CONFIG_SRC"/waybar/*.py "$CONFIG_SRC"/gtklock/*.sh "$CONFIG_SRC"/gtklock/*.py 2>/dev/null || true

echo ""
echo "[SUCCESS] Все конфиги связаны! Запустите 'python3 $DOTS_DIR/apply.py' для применения темы."
