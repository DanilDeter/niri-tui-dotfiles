#!/usr/bin/env python3
import glob, os, select, shutil, subprocess, sys, termios, time, tty
from rich.console import Console
from rich.layout import Layout
from rich.live import Live
from rich.panel import Panel
from rich.table import Table
from rich import box

console = Console()
cpu_hist = [0] * 18
gpu_hist = [0] * 18

def make_bar(pct, width=18):
    filled = min(width, max(0, int(pct * width / 100)))
    color = "#ff4d4d" if pct >= 85 else "#a5f0a5" if pct >= 65 else "#7fdf7f"
    return f"[{color}]{'█' * filled}[/][#2d5f2d]{'░' * (width - filled)}[/]"

def make_spark(arr):
    sparks = "▁▂▃▄▅▆▇█"
    return "".join(sparks[min(7, max(0, int(v * 7 / 100)))] for v in arr)

def get_cpu():
    def read():
        with open("/proc/stat") as f:
            p = [int(x) for x in f.readline().split()[1:8]]
        return p[0] + p[2], sum(p)
    u1, t1 = read()
    time.sleep(0.1)
    u2, t2 = read()
    pct = int((u2 - u1) * 100 / max(1, t2 - t1))

    temp = "N/A"
    for z in sorted(glob.glob("/sys/class/thermal/thermal_zone*/temp")):
        try:
            t = int(open(z).read().strip()) // 1000
            if 15 < t < 115:
                temp = f"{t}°C"
                break
        except Exception:
            pass
    return pct, temp

def get_gpu():
    # NVIDIA
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=utilization.gpu,temperature.gpu,memory.used,memory.total", "--format=csv,noheader,nounits"],
            stderr=subprocess.DEVNULL, text=True
        ).strip()
        if out:
            u, t, mu, mt = [x.strip() for x in out.splitlines()[0].split(",")]
            return int(u), f"{t}°C", f"{float(mu)/1024:.1f}/{float(mt)/1024:.1f} GB"
    except Exception:
        pass
    # AMD / Intel
    pct = 0
    for p in glob.glob("/sys/class/drm/card*/device/gpu_busy_percent"):
        try:
            pct = int(open(p).read().strip())
            break
        except Exception:
            pass
    temp = "N/A"
    for p in glob.glob("/sys/class/drm/card*/device/hwmon/hwmon*/temp1_input"):
        try:
            temp = f"{int(open(p).read().strip()) // 1000}°C"
            break
        except Exception:
            pass
    vram = ""
    for used_p in glob.glob("/sys/class/drm/card*/device/mem_info_vram_used"):
        tot_p = used_p.replace("used", "total")
        if os.path.exists(tot_p):
            try:
                u_g = int(open(used_p).read().strip()) / (1024**3)
                t_g = int(open(tot_p).read().strip()) / (1024**3)
                vram = f"{u_g:.1f}/{t_g:.1f} GB"
                break
            except Exception:
                pass
    return pct, temp, vram

def get_ram():
    mem = {}
    with open("/proc/meminfo") as f:
        for line in f:
            k, v = line.split(":")
            mem[k] = int(v.split()[0])
    tot = mem["MemTotal"] / 1048576
    avail = mem["MemAvailable"] / 1048576
    used = tot - avail
    pct = int(used * 100 / max(0.1, tot))
    return pct, used, tot

def get_disks():
    disks = []
    seen_devs = set()
    skip_fs = {"tmpfs", "devtmpfs", "proc", "sysfs", "cgroup2", "overlay", "squashfs", "efivarfs", "debugfs", "tracefs", "fusectl", "autofs"}
    with open("/proc/mounts") as f:
        for line in f:
            parts = line.split()
            dev, mnt, fstype = parts[0], parts[1], parts[2]
            if fstype in skip_fs or not dev.startswith("/dev/"):
                continue
            if dev in seen_devs and mnt != "/":
                continue
            seen_devs.add(dev)
            try:
                st = shutil.disk_usage(mnt)
                tot_g = st.total / (1024**3)
                used_g = st.used / (1024**3)
                pct = int(st.used * 100 / max(1, st.total))
                disks.append((mnt, dev.replace("/dev/", ""), pct, used_g, tot_g))
            except Exception:
                pass
    return disks

def build_ui():
    global cpu_hist, gpu_hist
    cpu_pct, cpu_temp = get_cpu()
    gpu_pct, gpu_temp, gpu_vram = get_gpu()
    ram_pct, ram_used, ram_tot = get_ram()
    disks = get_disks()

    cpu_hist = cpu_hist[1:] + [cpu_pct]
    gpu_hist = gpu_hist[1:] + [gpu_pct]

    # Таблица CPU / GPU / RAM
    compute = Table(box=None, expand=True, padding=(0, 1))
    compute.add_column("Метрика", style="bold #a5f0a5", width=8)
    compute.add_column("Шкала", width=20)
    compute.add_column("Загрузка", style="bold #7fdf7f", width=22)
    compute.add_column("График / Датчики", style="#5fbf5f")

    compute.add_row(
        "CPU",
        make_bar(cpu_pct),
        f"{cpu_pct:3d}%  │  TEMP: [bold #a5f0a5]{cpu_temp}[/]",
        make_spark(cpu_hist)
    )
    gpu_extra = f"VRAM: {gpu_vram}" if gpu_vram else make_spark(gpu_hist)
    compute.add_row(
        "GPU",
        make_bar(gpu_pct),
        f"{gpu_pct:3d}%  │  TEMP: [bold #a5f0a5]{gpu_temp}[/]",
        gpu_extra
    )
    compute.add_row(
        "RAM",
        make_bar(ram_pct),
        f"{ram_pct:3d}%  │  [bold #a5f0a5]{ram_used:.1f} / {ram_tot:.1f} GB[/]",
        f"Свободно: {ram_tot - ram_used:.1f} GB"
    )

    # Таблица накопителей
    storage = Table(box=None, expand=True, padding=(0, 1))
    storage.add_column("Раздел", style="bold #a5f0a5", width=9, no_wrap=True)
    storage.add_column("Диск", style="#5fbf5f", width=11, no_wrap=True)
    storage.add_column("Шкала", width=19, no_wrap=True)
    storage.add_column("Занято", style="bold #7fdf7f", no_wrap=True)

    for mnt, dev, pct, used_g, tot_g in disks:
        storage.add_row(
            mnt,
            dev,
            make_bar(pct),
            f"{pct:3d}% │ [bold #a5f0a5]{used_g:.1f}/{tot_g:.1f}G[/] ({tot_g - used_g:.1f}G free)"
        )

    layout = Layout()
    layout.split_column(
        Layout(Panel(compute, title="[bold #a5f0a5][ SYSTEM TELEMETRY ][/]", border_style="#2d5f2d", box=box.SQUARE), size=7),
        Layout(Panel(storage, title="[bold #a5f0a5][ STORAGE DRIVES ][/]", border_style="#2d5f2d", box=box.SQUARE))
    )
    return layout

def main():
    fd = sys.stdin.fileno()
    old_settings = termios.tcgetattr(fd)
    try:
        tty.setcbreak(fd)
        with Live(build_ui(), refresh_per_second=1, screen=True) as live:
            while True:
                if select.select([sys.stdin], [], [], 0.9)[0]:
                    ch = sys.stdin.read(1)
                    if ch in ("q", "Q", "\x1b"):
                        break
                live.update(build_ui())
    finally:
        termios.tcsetattr(fd, termios.TCSADRAIN, old_settings)

if __name__ == "__main__":
    main()
