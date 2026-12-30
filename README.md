**English** | [Русский](README.ru.md)

# Niri TUI Rice

A minimalist, keyboard-driven TUI rice for **Linux** (**Arch**, **Fedora**, **Debian / Ubuntu**) powered by the **Niri** compositor, featuring a unified theme engine and a custom 3-column ControlCenter.

## Screenshots

| Desktop & Live ASCII Wallpaper |       ControlCenter & Waybar Builder        |
| :---: | :---: |
|  ![Desktop](assets/main.png)   | ![ControlCenter](assets/control_center.png) |

| Tiling Workflow (Firefox + Elio + Neovim) | Alternative Theme Preset (Amber CRT) |
| :---: | :---: |
| ![Workflow](assets/workflow.png) | ![Themes](assets/themes.png) |

## Key Features

* **Unified Theme Engine (`theme.toml` + `apply.py`)**: A single color palette dynamically styles Niri, Waybar, Kitty, Elio, Fuzzel, Mako, GTKLOCK, Vim/Neovim, Qt5/Qt6, Firefox (`textfox`), Vesktop (`system24`), the `Ly` display manager, Fish (`Tide`), `lsd`, and `asciieye` live wallpapers.
* **ControlCenter (`Mod+I`)**: A 3-column Miller-style configuration hub navigated with arrow keys (`← / ↓ / ↑ / →`) or `h / j / k / l`:
  * **Visuals & Themes**: Built-in presets (*Matrix Phosphor*, *Amber CRT*, *Cyber Cyan*, *Monochrome Paper*), per-token HEX color customization with the ability to **save and manage custom themes**, window opacity, animations, layout `gaps`, default column width, focus-ring thickness, **window corner radius, shadows, focus-follows-mouse**, **1-click Nerd Font manager** (`JetBrainsMono`, `Terminess`, `BigBlueTerm437`), and a live interactive **Waybar Module Builder** (`Shift + ←/→` or `Shift + H/L`).
  * **Displays**: Monitor overview and configuration for resolution, refresh rate, scale, and layout coordinates.
  * **Devices**: Mouse acceleration speed, natural scrolling, XKB layout switching, `wiremix` audio mixer, smart networking (`wlctl` for Wi-Fi / `nmtui` for Ethernet), modular `bluetui` Bluetooth, and **1-click USB storage mounter/ejector** (`udiskie` + `Elio`).
  * **System**: Wallpaper mode and central logo switcher (`asciieye` / custom images via `swww` / solid background), auto-lock idle timer, power profiles, weather location, `sysdash` resource monitor, **instant live RU / EN interface localization** (with Cyrillic keybindings), one-click Git backup, and **safe GitHub self-updater** (preserves user themes & monitor overrides).
  * **Window Rules & Keybinds Editors (`Mod+/`)**: Inspect, create, and edit Niri window rules and keybindings directly from the TUI.
* **Zero Bloatware Modularity**: Optional tools (`bluetui`, `swww`, `power-profiles-daemon`, `asciieye`) can be installed or removed on demand in one click.

## Supported OS & Shells

| Component | Support Level | Details |
| :--- | :--- | :--- |
| **Arch Linux** *(EndeavourOS, CachyOS)* | **Full (Out of the Box)** | Automatic setup via `pacman` + AUR (`yay` / `paru`) |
| **Fedora / Debian / Ubuntu** | **Supported** | Auto-detected in `install.sh` (`dnf` / `apt` + COPR/Cargo) + cross-distro `os_pkg.py` inside `ControlCenter` |
| **Fish (`Tide`)** | **Full Palette Sync** | Lean prompt style + 24-bit `LS_COLORS` |
| **Zsh (`Oh My Zsh` + `Powerlevel10k`)** | **Full Palette Sync** | Auto-generated `rice-env.sh` + Lean P10k theme |
| **Bash / Brush** | **Supported** | Automatic `LS_COLORS` & environment integration |

## Quick Installation

```bash
git clone https://github.com/DanilDeter/niri-tui-dotfiles.git ~/dotfiles
cd ~/dotfiles
./install.sh
```

## Modular TUI App Store & Smart Weather

* **Zero Bloatware Architecture**: Optional utilities (`linecast`, `SkyCast`, `calinator`, `veet`, `kew`, `usbtree`, `tuistore`) are kept out of the mandatory install and can be installed, launched, or removed in 1 click inside **ControlCenter → 7. Apps & Modules**.
* **Dual-Layer Weather (`WTHR`)**: Hovering over the Waybar weather module displays a fastfetch-style ASCII weather card via **SkyCast**, while clicking opens the full interactive radar/forecast TUI via **linecast**.

## Keybindings

| Shortcut | Action |
| :--- | :--- |
| `Mod + Return` | Open **Kitty** terminal |
| `Mod + D` | Launch **Fuzzel** app launcher |
| `Mod + E` | Open **Elio** file manager |
| `Mod + W` | Open **Firefox** browser |
| `Mod + I` | Open **ControlCenter** |
| `Mod + /` | Keybinds cheatsheet & editor |
| `Mod + Q` | Close focused window |
| `Mod + ← / →` or `Mod + H / L` | Focus left / right column |
| `Mod + Shift + ← / →` or `Mod + Shift + H / L` | Move column left / right |
| `Mod + Ctrl + ← / →` or `Mod + Ctrl + H / L` | Switch workspaces |
| `Mod + Ctrl + Shift + ← / →` or `Mod + Ctrl + Shift + H / L` | Move window to workspace |
| `Mod + Alt + L` | Lock screen (**gtklock**) |

## Credits & Used Projects

* [niri](https://github.com/niri-wm/niri.git) — Scrollable-tiling Wayland compositor
* [Waybar](https://github.com/Alexays/Waybar.git) — Highly customizable Wayland bar
* [Elio](https://github.com/sxelio/elio.git) — Blazing fast terminal file manager (inspiration for ControlCenter's 3-column navigation)
* [Kitty](https://github.com/kovidgoyal/kitty.git) — GPU-accelerated terminal emulator
* [Textual](https://github.com/Textualize/textual.git) — Python TUI framework powering `ControlCenter`
* [textfox](https://github.com/adriankarlen/textfox.git) — Minimalist TUI theme for Firefox
* [Vimium C](https://github.com/gdh1995/vimium-c.git) — Keyboard-driven browser navigation
* [Fuzzel](https://codeberg.org/dnkl/fuzzel.git) — Fast Wayland application launcher
* [Mako](https://github.com/emersion/mako.git) — Lightweight notification daemon
* [gtklock](https://github.com/jovanlanik/gtklock.git) — GTK4 Wayland screen locker
* [Ly](https://github.com/fairyglade/ly.git) — TUI display manager
* [wiremix](https://github.com/tsowell/wiremix.git) — TUI audio mixer for PipeWire
* [calinator](https://github.com/smanookian/calinator.git) — Terminal calendar widget
* [swww](https://github.com/LGFae/swww.git) — Efficient animated wallpaper daemon for Wayland
* [bluetui](https://github.com/pythops/bluetui.git) — TUI Bluetooth manager
* [xdg-desktop-portal-termfilechooser](https://github.com/GermainZ/xdg-desktop-portal-termfilechooser.git) — Native file dialogs via Elio
* [asciieye](https://github.com/excepterr/asciieye.git) — Live ASCII shader wallpaper
* [system24](https://github.com/refact0r/system24.git) — TUI theme for Vesktop / Vencord with palette sync
* [linecast](https://github.com/ashuttl/linecast.git) — Interactive terminal weather, radar, moon & sky viewer
* [SkyCast](https://github.com/prosto-chuvak/SkyCast.git) — Fastfetch-style ASCII weather card for Waybar tooltip
* [wlctl](https://github.com/aashish-thapa/wlctl.git) — Modern TUI Wi-Fi manager for Wayland
* [veet](https://github.com/swadhinbiswas/veet.git) — Smart package & residual config uninstaller
* [kew](https://github.com/ravachol/kew.git) — Minimalist terminal music player
* [usbtree](https://github.com/gnomeria/usbtree.git) — USB bus topology & power inspector
* [tuistore](https://github.com/Gheat1/tuistore.git) — Curated store of 800+ TUI applications

## Credits & Development

* **Concept, Design & Testing:** DanilDeter
* **Programming & Script Architecture:** **Gemini 4 Hydrogen**
