#!/usr/bin/env python3
import glob, os, subprocess, time, urllib.request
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

cpu_hist = [0] * 10
gpu_hist = [0] * 10
last_w = ""
last_w_ts = 0

def get_weather():
    global last_w, last_w_ts
    if time.time() - last_w_ts > 1800:
        last_w_ts = time.time()
        try:
            host = "wttr" + ".in"
            url = f"https://{host}/Yekaterinburg?lang=ru&format=%t+%C"
            req = urllib.request.urlopen(url, timeout=2)
            w = req.read().decode("utf-8", errors="replace").strip()
            if w and "<" not in w and "Unknown" not in w:
                last_w = " ".join(w.split())
        except Exception:
            pass
    return last_w

def get_cpu():
    def read():
        with open("/proc/stat") as f:
            p = [int(x) for x in f.readline().split()[1:8]]
        return p[0] + p[2], sum(p)
    u1, t1 = read()
    time.sleep(0.15)
    u2, t2 = read()
    return int((u2 - u1) * 100 / max(1, (t2 - t1)))

def get_gpu():
    try:
        out = subprocess.check_output(
            ["nvidia-smi", "--query-gpu=utilization.gpu", "--format=csv,noheader,nounits"],
            stderr=subprocess.DEVNULL, text=True
        ).strip()
        if out:
            return int(out.splitlines()[0])
    except Exception:
        pass
    for path in glob.glob("/sys/class/drm/card*/device/gpu_busy_percent"):
        try:
            return int(open(path).read().strip())
        except Exception:
            pass
    return 0

def sparkline(arr):
    sparks = "▁▂▃▄▅▆▇█"
    return "".join(sparks[min(7, max(0, v * 7 // 100))] for v in arr)

def set_weather_label(text):
    uid = os.getuid()
    subprocess.run([
        "busctl", "call", "org.freedesktop.Accounts",
        f"/org/freedesktop/Accounts/User{uid}",
        "org.freedesktop.Accounts.User", "SetRealName", "s", text
    ], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

def get_lines():
    global cpu_hist, gpu_hist
    cpu = get_cpu()
    gpu = get_gpu()
    cpu_hist = cpu_hist[1:] + [cpu]
    gpu_hist = gpu_hist[1:] + [gpu]

    mem = {}
    with open("/proc/meminfo") as f:
        for l in f:
            k, v = l.split(":")
            mem[k] = int(v.split()[0])
    used_g = (mem["MemTotal"] - mem["MemAvailable"]) / 1048576
    tot_g = mem["MemTotal"] / 1048576
    ram_pct = int(used_g * 100 / max(0.1, tot_g))

    w = get_weather()
    set_weather_label(f"Погода: {w}" if w else "danil")

    l1 = f"CPU {cpu:2d}% {sparkline(cpu_hist)}"
    l2 = f"GPU {gpu:2d}% {sparkline(gpu_hist)}"
    l3 = f"MEM {ram_pct:2d}% ({used_g:.1f}/{tot_g:.0f}G)"
    return l1, l2, l3


class SysMonMPRIS:
    def __init__(self, conn):
        self.conn = conn
        self.l1, self.l2, self.l3 = get_lines()
        GLib.timeout_add_seconds(2, self.update)

    def metadata(self):
        return GLib.Variant("a{sv}", {
            "mpris:trackid": GLib.Variant("o", "/org/mpris/MediaPlayer2/Track/1"),
            "xesam:title": GLib.Variant("s", self.l1),
            "xesam:album": GLib.Variant("s", self.l2),
            "xesam:artist": GLib.Variant("as", [self.l3]),
        })

    def update(self):
        self.l1, self.l2, self.l3 = get_lines()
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
try:
    GLib.MainLoop().run()
finally:
    set_weather_label("danil")

