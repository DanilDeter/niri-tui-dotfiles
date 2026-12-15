#!/usr/bin/env bash
set -e

DOTS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
echo "=== Installing niri-tui-dotfiles ==="

# 1. Определение ОС и установка базовых пакетов
if command -v pacman >/dev/null 2>&1; then
    echo "[1/5] Detected Arch Linux (pacman)..."
    CORE_PKGS=(
        niri waybar kitty yazi lsd fuzzel mako gtklock swayidle
        python python-textual ttf-jetbrains-mono-nerd
        qt5ct qt6ct vim neovim brightnessctl pamixer playerctl
        networkmanager udisks2 udiskie xdg-desktop-portal xdg-desktop-portal-gtk
    )
    sudo pacman -S --needed --noconfirm "${CORE_PKGS[@]}"

    AUR_HELPER=$(command -v yay || command -v paru || true)
    if [ -n "$AUR_HELPER" ]; then
        echo "[2/5] Installing AUR TUI utilities ($AUR_HELPER)..."
        $AUR_HELPER -S --needed --noconfirm wiremix calinator xdg-desktop-portal-termfilechooser-git || true
    fi
elif command -v dnf >/dev/null 2>&1; then
    echo "[1/5] Detected Fedora / RHEL (dnf)..."
    sudo dnf install -y niri waybar kitty lsd fuzzel mako gtklock swayidle \
        python3 python3-textual qt5ct qt6ct vim neovim brightnessctl pamixer \
        playerctl NetworkManager udisks2 udiskie xdg-desktop-portal xdg-desktop-portal-gtk || true
    echo "[!] Note: Install JetBrainsMono Nerd Font, yazi, wiremix and calinator via COPR/Cargo if needed."
elif command -v apt-get >/dev/null 2>&1; then
    echo "[1/5] Detected Debian / Ubuntu (apt)..."
    sudo apt-get update && sudo apt-get install -y waybar kitty lsd fuzzel mako swayidle \
        python3 python3-textual qt5ct qt6ct vim neovim brightnessctl pamixer \
        playerctl network-manager udisks2 udiskie xdg-desktop-portal xdg-desktop-portal-gtk || true
    echo "[!] Note: On Debian/Ubuntu, install niri, gtklock, yazi and JetBrainsMono Nerd Font from GitHub releases/Cargo."
else
    echo "[!] Unknown package manager. Please install dependencies manually (see README.md)."
fi

# 2. Опциональные модули
read -rp "Enable live ASCII wallpaper (asciieye) by default? [y/N]: " ans_eye
if [[ "$ans_eye" =~ ^[Yy]$ ]]; then
    command -v pacman >/dev/null 2>&1 && sudo pacman -S --needed --noconfirm python-gobject gtk4-layer-shell webkitgtk-6.0 || true
    sed -i 's/wallpaper_mode.*/wallpaper_mode = "asciieye"/' "$DOTS/theme.toml"
else
    sed -i 's/wallpaper_mode.*/wallpaper_mode = "none"/' "$DOTS/theme.toml"
fi

# 3. Создание символических ссылок
echo "[3/5] Linking configurations (~/.config)..."
mkdir -p ~/.config ~/.vim ~/.config/nvim "$HOME/.config/vesktop/themes" "$HOME/.config/vesktop/settings"
CONFIG_DIRS=(niri waybar kitty yazi lsd fuzzel mako gtklock qt5ct qt6ct xdg-desktop-portal-termfilechooser fish)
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
ln -sf "$DOTS/config/vesktop/themes/system24.theme.css" "$HOME/.config/vesktop/themes/system24.theme.css"

# 4. Применение единой темы (генерация конфигов под все шеллы и приложения)
echo "[4/5] Applying unified theme (apply.py)..."
chmod +x "$DOTS/apply.py" "$DOTS/control_center.py"
find "$DOTS/config" -type f \( -name "*.sh" -o -name "*.py" \) -exec chmod +x {} +
python3 "$DOTS/apply.py"

echo "[5/5] Done! Log out or press Mod+Shift+E to reload Niri."
