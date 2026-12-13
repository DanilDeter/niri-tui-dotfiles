#!/usr/bin/env python3
import os, subprocess, time, urllib.request
from gi.repository import Gio, GLib

XML = """
<node>
  <interface name="org.mpris.MediaPlayer2">
    <method name="Raise"/><method name="Quit"/>
    <property name="CanQuit" type="b" access="read"/>
    <property name="CanRaise" type="b" access="read"/>
    <property name="HasTrackList" type="b" access="read"/>
  </interface>
  <interface name="org.mpris.MediaPlayer2.Player">
    <method name="Next"/><method name="Previous"/><method name="Pause"/>
    <method name="PlayPause"/><method name="Stop"/><method name="Play"/>
    <property name="PlaybackStatus" type="s" access="read"/>
    <property name="Metadata" type="a{sv}" access="read"/>
    <property name="CanGoNext" type="b" access="read"/>
    <property name="CanGoPrevious" type="b" access="read"/>
    <property name="CanPlay" type="b" access="read"/>
    <property name="CanPause" type="b" access="read"/>
    <property name="CanControl" type="b" access="read"/>
  </interface>
</node>
"""

hist = [0] * 6
last_weather = ""
last_weather_ts = 0

def get_weather():
    global last_weather, last_weather_ts
    if time.time() - last_weather_ts > 1800:
        last_weather_ts = time.time()
        try:
            host = "wttr" + ".in"
            url = f"https://{host}/Yekaterinburg?format=%t+(%f)"
            req = urllib.request.urlopen(url, timeout=2)
            w = req.read().decode("utf-8", errors="replace").strip()
            if w and "<" not in w and "Unknown" not in w:
                last_weather = " ".join(w.split())
        except Exception:
            pass
    return last_weather

def get_cpu():
    def read_stat():
        with open("/proc/stat") as f:
            parts = [int(x) for x in f.readline().split()[1:8]]
        return parts[0] + parts[2], sum(parts)
    u1, t1 = read_stat()
    time.sleep(0.15)
    u2, t2 = read_stat()
    return int((u2 - u1) * 100 / max(1, (t2 - t1)))

def get_media_progress():
    try:
        status = subprocess.check_output(
            ["playerctl", "-i", "sysmon", "status"],
            stderr=subprocess.DEVNULL, text=True
        ).strip()
        if status != "Playing":
            return None, None
        title = subprocess.check_output(
            ["playerctl", "-i", "sysmon", "metadata", "--format", "{{title}}"],
            stderr=subprocess.DEVNULL, text=True, errors="replace"
        ).strip()
        pos = int(float(subprocess.check_output(
            ["playerctl", "-i", "sysmon", "position"],
            stderr=subprocess.DEVNULL, text=True
        ).strip()))
        len_us = int(subprocess.check_output(
            ["playerctl", "-i", "sysmon", "metadata", "mpris:length"],
            stderr=subprocess.DEVNULL, text=True
        ).strip())
        tot = max(1, len_us // 1000000)
        filled = min(8, max(0, pos * 8 // tot))
        bar = "█" * filled + "░" * (8 - filled)
        t_str = f"{pos//60:02d}:{pos%60:02d}"
        return f"   {title[:18]}", f"[{bar}] {t_str}"
    except Exception:
        return None, None

def get_stats():
    global hist
    cpu = get_cpu()
    hist = hist[1:] + [cpu]
    sparks = "▁▂▃▄▅▆▇█"
    graph = "".join(sparks[min(7, max(0, v * 7 // 100))] for v in hist)

    temp = ""
    for z in ("/sys/class/thermal/thermal_zone0/temp", "/sys/class/thermal/thermal_zone1/temp"):
        if os.path.exists(z):
            try:
                t = int(open(z).read().strip()) // 1000
                if 10 < t < 120:
                    temp = f" {t}°C"
                    break
            except Exception:
                pass

    mem_info = {}
    with open("/proc/meminfo") as f:
        for line in f:
            k, v = line.split(":")
            mem_info[k] = int(v.split()[0])
    total_g = mem_info["MemTotal"] / 1048576
    used_g = (mem_info["MemTotal"] - mem_info["MemAvailable"]) / 1048576

    up_sec = int(float(open("/proc/uptime").read().split()[0]))
    up = f"{up_sec // 3600}h {(up_sec % 3600) // 60}m"

    line1 = f"CPU {cpu:2d}% {graph}{temp}"
    line2 = f"RAM {used_g:.1f}/{total_g:.0f}G │ {up}"

    track, prog = get_media_progress()
    if track and prog:
        line2 = prog
        line3 = track
    else:
        w = get_weather()
        line3 = f"EKB │ {w}" if w else "STATUS │ LOCKED"

    return line1, line2, line3

class SysMonMPRIS:
    def __init__(self, conn):
        self.conn = conn
        self.l1, self.l2, self.l3 = get_stats()
        GLib.timeout_add_seconds(2, self.update)

    def metadata(self):
        return GLib.Variant("a{sv}", {
            "mpris:trackid": GLib.Variant("o", "/org/mpris/MediaPlayer2/Track/1"),
            "xesam:title": GLib.Variant("s", self.l1),
            "xesam:album": GLib.Variant("s", self.l2),
            "xesam:artist": GLib.Variant("as", [self.l3]),
        })

    def update(self):
        self.l1, self.l2, self.l3 = get_stats()
        changed = {"Metadata": self.metadata()}
        self.conn.emit_signal(
            None, "/org/mpris/MediaPlayer2",
            "org.freedesktop.DBus.Properties", "PropertiesChanged",
            GLib.Variant("(sa{sv}as)", ("org.mpris.MediaPlayer2.Player", changed, []))
        )
        return True


    def get_prop(self, conn, sender, path, iface, prop):
        if prop == "Identity": return GLib.Variant("s", "SysMon")
        if prop == "PlaybackStatus": return GLib.Variant("s", "Playing")
        if prop == "Metadata": return self.metadata()
        if prop.startswith("Can") or prop == "HasTrackList": return GLib.Variant("b", False)
        return None

def on_bus_acquired(conn, name):
    info = Gio.DBusNodeInfo.new_for_xml(XML)
    srv = SysMonMPRIS(conn)
    for iface in info.interfaces:
        conn.register_object("/org/mpris/MediaPlayer2", iface, None, srv.get_prop, None)

Gio.bus_own_name(Gio.BusType.SESSION, "org.mpris.MediaPlayer2.sysmon",
                 Gio.BusNameOwnerFlags.NONE, on_bus_acquired, None, None)
GLib.MainLoop().run()
