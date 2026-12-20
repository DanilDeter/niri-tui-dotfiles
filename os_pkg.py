#!/usr/bin/env python3
import os, shutil

GH = "https://github.com"

def detect_os_family() -> str:
    if shutil.which("pacman"):
        return "arch"
    if shutil.which("dnf"):
        return "fedora"
    if shutil.which("apt-get") or shutil.which("apt"):
        return "debian"
    try:
        txt = open("/etc/os-release", encoding="utf-8").read().lower()
        if "arch" in txt or "cachyos" in txt or "endeavouros" in txt:
            return "arch"
        if "fedora" in txt or "nobara" in txt or "rhel" in txt:
            return "fedora"
        if "debian" in txt or "ubuntu" in txt or "mint" in txt or "pop" in txt:
            return "debian"
    except Exception:
        pass
    return "arch"

def _nf_archive_cmd(nf_name: str) -> str:
    return (
        f'mkdir -p "$HOME/.local/share/fonts/{nf_name}" && '
        f'curl -fL "{GH}/ryanoasis/nerd-fonts/releases/latest/download/{nf_name}.tar.xz" '
        f'| tar -xJ -C "$HOME/.local/share/fonts/{nf_name}" && fc-cache -fv'
    )

def _smart_git_cmd(repo_path: str, bin_name: str) -> str:
    return (
        f'rm -rf /tmp/tui_bld && git clone --depth 1 "{GH}/{repo_path}.git" /tmp/tui_bld && cd /tmp/tui_bld && '
        f'mkdir -p "$HOME/.local/bin" && '
        f'if [ -f Cargo.toml ]; then cargo install --path .; '
        f'elif [ -f go.mod ]; then '
        f'  if [ -d ./cmd/vps-manager ]; then go build -o "$HOME/.local/bin/{bin_name}" ./cmd/vps-manager; '
        f'  else GOBIN="$HOME/.local/bin" go install ./...; fi; '
        f'elif [ -f pyproject.toml ] || [ -f setup.py ]; then pip install --user --break-system-packages .; '
        f'elif [ -f Makefile ]; then make && sudo make install; '
        f'elif [ -f "{bin_name}" ]; then install -m 755 "{bin_name}" "$HOME/.local/bin/{bin_name}"; '
        f'elif [ -f "{bin_name}.sh" ]; then install -m 755 "{bin_name}.sh" "$HOME/.local/bin/{bin_name}"; '
        f'elif [ -f "{bin_name}.py" ]; then install -m 755 "{bin_name}.py" "$HOME/.local/bin/{bin_name}"; '
        f'fi && cd "$HOME" && rm -rf /tmp/tui_bld'
    )

PKG_DB = {
    "qalc": {
        "arch": ("sudo pacman -S --needed libqalculate", "sudo pacman -Rns --noconfirm libqalculate"),
        "fedora": ("sudo dnf install -y libqalculate", "sudo dnf remove -y libqalculate"),
        "debian": ("sudo apt-get update && sudo apt-get install -y qalc", "sudo apt-get remove -y qalc"),
    },
    "ttf-terminess-nerd": {
        "arch": ("sudo pacman -S --needed ttf-terminess-nerd", "sudo pacman -Rns --noconfirm ttf-terminess-nerd"),
        "fedora": (_nf_archive_cmd("Terminus"), 'rm -rf "$HOME/.local/share/fonts/Terminus" && fc-cache -fv'),
        "debian": (_nf_archive_cmd("Terminus"), 'rm -rf "$HOME/.local/share/fonts/Terminus" && fc-cache -fv'),
    },
    "ttf-bigblueterminal-nerd": {
        "arch": ("sudo pacman -S --needed ttf-bigblueterminal-nerd", "sudo pacman -Rns --noconfirm ttf-bigblueterminal-nerd"),
        "fedora": (_nf_archive_cmd("BigBlueTerminal"), 'rm -rf "$HOME/.local/share/fonts/BigBlueTerminal" && fc-cache -fv'),
        "debian": (_nf_archive_cmd("BigBlueTerminal"), 'rm -rf "$HOME/.local/share/fonts/BigBlueTerminal" && fc-cache -fv'),
    },
    "bluetui": {
        "arch": ("sudo pacman -S --needed bluetui", "sudo pacman -Rns --noconfirm bluetui"),
        "fedora": ("cargo install bluetui", "cargo uninstall bluetui"),
        "debian": ("cargo install bluetui", "cargo uninstall bluetui"),
    },
    "swww": {
        "arch": ("sudo pacman -S --needed swww", "sudo pacman -Rns --noconfirm swww"),
        "fedora": ("sudo dnf install -y swww || cargo install swww", "sudo dnf remove -y swww 2>/dev/null || cargo uninstall swww"),
        "debian": ("cargo install swww", "cargo uninstall swww"),
    },
    "power-profiles-daemon": {
        "arch": ("sudo pacman -S --needed power-profiles-daemon && sudo systemctl enable --now power-profiles-daemon", "sudo pacman -Rns --noconfirm power-profiles-daemon"),
        "fedora": ("sudo dnf install -y power-profiles-daemon && sudo systemctl enable --now power-profiles-daemon", "sudo dnf remove -y power-profiles-daemon"),
        "debian": ("sudo apt-get update && sudo apt-get install -y power-profiles-daemon && sudo systemctl enable --now power-profiles-daemon", "sudo apt-get remove -y power-profiles-daemon"),
    },
    "asciieye": {
        "arch": ("yay -S --needed asciieye-git || " + _smart_git_cmd("excepterr/asciieye", "asciieye"), "sudo pacman -Rns --noconfirm asciieye-git 2>/dev/null || cargo uninstall asciieye"),
        "fedora": (_smart_git_cmd("excepterr/asciieye", "asciieye"), "cargo uninstall asciieye"),
        "debian": (_smart_git_cmd("excepterr/asciieye", "asciieye"), "cargo uninstall asciieye"),
    },
    "wlctl": {
        "arch": ("yay -S --needed wlctl-bin || cargo install wlctl", "sudo pacman -Rns --noconfirm wlctl-bin 2>/dev/null || cargo uninstall wlctl"),
        "fedora": ("cargo install wlctl", "cargo uninstall wlctl"),
        "debian": ("cargo install wlctl", "cargo uninstall wlctl"),
    },
    "calinator": {
        "arch": ("yay -S --needed calinator || cargo install calinator", "sudo pacman -Rns --noconfirm calinator 2>/dev/null || cargo uninstall calinator"),
        "fedora": ("cargo install calinator", "cargo uninstall calinator"),
        "debian": ("cargo install calinator", "cargo uninstall calinator"),
    },
    "kew": {
        "arch": ("yay -S --needed kew", "sudo pacman -Rns --noconfirm kew"),
        "fedora": ("sudo dnf install -y kew", "sudo dnf remove -y kew"),
        "debian": ("sudo apt-get update && sudo apt-get install -y kew", "sudo apt-get remove -y kew"),
    },
    "usbtree": {
        "arch": (f"yay -S --needed usbtree-bin || cargo install --git {GH}/gnomeria/usbtree.git", "sudo pacman -Rns --noconfirm usbtree-bin 2>/dev/null || cargo uninstall usbtree"),
        "fedora": (f"cargo install --git {GH}/gnomeria/usbtree.git", "cargo uninstall usbtree"),
        "debian": (f"cargo install --git {GH}/gnomeria/usbtree.git", "cargo uninstall usbtree"),
    },
    "linecast": {
        "arch": (f"pip install --user --break-system-packages git+{GH}/ashuttl/linecast.git", "pip uninstall -y --break-system-packages linecast"),
        "fedora": (f"pip install --user --break-system-packages git+{GH}/ashuttl/linecast.git", "pip uninstall -y --break-system-packages linecast"),
        "debian": (f"pip install --user --break-system-packages git+{GH}/ashuttl/linecast.git", "pip uninstall -y --break-system-packages linecast"),
    },
    "skycast": {
        "arch": (f"cargo install --git {GH}/prosto-chuvak/SkyCast.git", "cargo uninstall SkyCast"),
        "fedora": (f"cargo install --git {GH}/prosto-chuvak/SkyCast.git", "cargo uninstall SkyCast"),
        "debian": (f"cargo install --git {GH}/prosto-chuvak/SkyCast.git", "cargo uninstall SkyCast"),
    },
    "veet": {
        "arch": (_smart_git_cmd("swadhinbiswas/veet", "veet"), "cargo uninstall veet"),
        "fedora": (_smart_git_cmd("swadhinbiswas/veet", "veet"), "cargo uninstall veet"),
        "debian": (_smart_git_cmd("swadhinbiswas/veet", "veet"), "cargo uninstall veet"),
    },
    "tuistore": {
        "arch": (_smart_git_cmd("Gheat1/tuistore", "tuistore"), "cargo uninstall tuistore"),
        "fedora": (_smart_git_cmd("Gheat1/tuistore", "tuistore"), "cargo uninstall tuistore"),
        "debian": (_smart_git_cmd("Gheat1/tuistore", "tuistore"), "cargo uninstall tuistore"),
    },
}

def pkg_install_cmd(key: str) -> str:
    fam = detect_os_family()
    entry = PKG_DB.get(key)
    if entry and fam in entry:
        return entry[fam][0]
    if fam == "arch":
        return f"sudo pacman -S --needed {key}"
    if fam == "fedora":
        return f"sudo dnf install -y {key}"
    return f"sudo apt-get update && sudo apt-get install -y {key}"

def pkg_remove_cmd(key: str) -> str:
    fam = detect_os_family()
    entry = PKG_DB.get(key)
    if entry and fam in entry:
        return entry[fam][1]
    if fam == "arch":
        return f"sudo pacman -Rns --noconfirm {key}"
    if fam == "fedora":
        return f"sudo dnf remove -y {key}"
    return f"sudo apt-get remove -y {key}"
