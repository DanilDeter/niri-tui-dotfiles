#!/usr/bin/env bash
set -e

DOTS="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"
echo "=== Installing niri-tui-dotfiles ==="

install_nf_jetbrains() {
    if ! fc-list | grep -qi "JetBrainsMono"; then
        echo "[*] Installing JetBrainsMono Nerd Font..."
        mkdir -p "$HOME/.local/share/fonts/JetBrainsMono"
        curl -fL "https://github.com/ryanoasis/nerd-fonts/releases/latest/download/JetBrainsMono.tar.xz" \
            | tar -xJ -C "$HOME/.local/share/fonts/JetBrainsMono"
        fc-cache -fv >/dev/null 2>&1 || true
    fi
}

# 1. Определение ОС и установка базовых пакетов
if command -v pacman >/dev/null 2>&1; then
    echo "[1/5] Detected Arch Linux (pacman)..."
    CORE_PKGS=(
        niri waybar kitty lsd fuzzel mako gtklock swayidle
        python python-textual ttf-jetbrains-mono-nerd
        qt5ct qt6ct vim neovim brightnessctl pamixer playerctl
        networkmanager udisks2 udiskie xdg-desktop-portal xdg-desktop-portal-gtk
    )
    sudo pacman -S --needed --noconfirm "${CORE_PKGS[@]}"

    AUR_HELPER=$(command -v yay || command -v paru || true)
    if [ -n "$AUR_HELPER" ]; then
        echo "[2/5] Installing AUR TUI utilities ($AUR_HELPER)..."
        $AUR_HELPER -S --needed --noconfirm wiremix wlctl-bin elio-fm xdg-desktop-portal-termfilechooser-git || true
    fi
elif command -v dnf >/dev/null 2>&1; then
    echo "[1/5] Detected Fedora / RHEL (dnf)..."
    sudo dnf install -y dnf-plugins-core curl tar xz cargo rust || true
    sudo dnf copr enable -y yalter/niri || true
    sudo dnf install -y niri waybar kitty lsd fuzzel mako gtklock swayidle \
        python3 python3-textual qt5ct qt6ct vim neovim brightnessctl pamixer \
        playerctl NetworkManager udisks2 udiskie xdg-desktop-portal xdg-desktop-portal-gtk || true
    install_nf_jetbrains
    echo "[2/5] Installing Rust TUI utilities (elio, wiremix)..."
    command -v elio >/dev/null 2>&1 || cargo install --git https://github.com/elio-fm/elio.git || true
    command -v wiremix >/dev/null 2>&1 || cargo install wiremix || true
elif command -v apt-get >/dev/null 2>&1; then
    echo "[1/5] Detected Debian / Ubuntu (apt)..."
    sudo apt-get update && sudo apt-get install -y curl tar xz-utils cargo rustc pkg-config \
        libwayland-dev libxkbcommon-dev libudev-dev libinput-dev libgbm-dev libseat-dev \
        libpipewire-0.3-dev waybar kitty lsd fuzzel mako swayidle \
        python3 python3-textual qt5ct qt6ct vim neovim brightnessctl pamixer \
        playerctl network-manager udisks2 udiskie xdg-desktop-portal xdg-desktop-portal-gtk || true
    install_nf_jetbrains
    echo "[2/5] Building Niri & Rust TUI utilities (elio, wiremix)..."
    command -v niri >/dev/null 2>&1 || cargo install --git https://github.com/niri-wm/niri.git niri || true
    command -v elio >/dev/null 2>&1 || cargo install --git https://github.com/elio-fm/elio.git || true
    command -v wiremix >/dev/null 2>&1 || cargo install wiremix || true
else
    echo "[!] Unknown package manager. Please install dependencies manually (see README.md)."
fi

# 2. Опциональные модули (живые обои asciieye)
read -rp "Enable live ASCII wallpaper (asciieye) by default? [y/N]: " ans_eye
if [[ "$ans_eye" =~ ^[Yy]$ ]]; then
    if command -v pacman >/dev/null 2>&1; then
        sudo pacman -S --needed --noconfirm python-gobject gtk4-layer-shell webkitgtk-6.0 || true
    elif command -v dnf >/dev/null 2>&1; then
        sudo dnf install -y python3-gobject gtk4-layer-shell webkitgtk6.0 || true
    elif command -v apt-get >/dev/null 2>&1; then
        sudo apt-get install -y python3-gi gir1.2-gtk-4.0 libgtk4-layer-shell-dev gir1.2-webkit-6.0 || true
    fi
    sed -i 's/wallpaper_mode.*/wallpaper_mode = "asciieye"/' "$DOTS/theme.toml"
else
    sed -i 's/wallpaper_mode.*/wallpaper_mode = "none"/' "$DOTS/theme.toml"
fi

# 3. Создание символических ссылок
echo "[3/5] Linking configurations (~/.config)..."
mkdir -p ~/.config ~/.vim ~/.config/nvim "$HOME/.config/vesktop/themes" "$HOME/.config/vesktop/settings"
CONFIG_DIRS=(niri waybar kitty elio lsd fuzzel mako gtklock qt5ct qt6ct xdg-desktop-portal-termfilechooser fish)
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

command -v elio >/dev/null 2>&1 && elio portal enable >/dev/null 2>&1 || true

# 4. Применение единой темы (генерация конфигов под все шеллы и приложения)
echo "[4/5] Applying unified theme (apply.py)..."
chmod +x "$DOTS/apply.py" "$DOTS/control_center.py" "$DOTS/os_pkg.py"
find "$DOTS/config" -type f \( -name "*.sh" -o -name "*.py" \) -exec chmod +x {} +
python3 "$DOTS/apply.py"

echo "[5/5] Done! Log out or press Mod+Shift+E to reload Niri."
