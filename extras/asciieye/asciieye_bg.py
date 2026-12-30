import base64
import json
import mimetypes
import os
import gi
gi.require_version('Gtk', '4.0')
gi.require_version('Gdk', '4.0')
gi.require_version('WebKit', '6.0')
gi.require_version('Gtk4LayerShell', '1.0')
from gi.repository import Gtk, Gdk, Gio, GLib, WebKit, Gtk4LayerShell

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PROJECT_JSON = f"{BASE_DIR}/wlp-ng/project.json"
INDEX_HTML = f"file://{BASE_DIR}/wlp-ng/index.html"

def load_props():
    with open(PROJECT_JSON, "r", encoding="utf-8") as f:
        data = json.load(f)
    raw_props = data.get("general", {}).get("properties", {})
    props = {}

    for k, v in raw_props.items():
        if "value" not in v or k == "theme":
            continue
        val = v["value"]
        if k == "sealimage" and isinstance(val, str) and val.strip():
            path = os.path.expanduser(val.strip())
            if os.path.isfile(path):
                mime, _ = mimetypes.guess_type(path)
                mime = mime or "image/png"
                with open(path, "rb") as img_f:
                    b64 = base64.b64encode(img_f.read()).decode("ascii")
                val = f"data:{mime};base64,{b64}"
        props[k] = {"value": val}

    return json.dumps(props)

def on_load_changed(webview, load_event, props_json):
    if load_event == WebKit.LoadEvent.FINISHED:
        js = f"""
        if (window.wallpaperPropertyListener && window.wallpaperPropertyListener.applyUserProperties) {{
            window.wallpaperPropertyListener.applyUserProperties({props_json});
        }}
        """
        webview.evaluate_javascript(js, -1, None, None, None, None, None)

def create_bg_window(app, monitor, props_json):
    win = Gtk.ApplicationWindow(application=app)
    Gtk4LayerShell.init_for_window(win)
    Gtk4LayerShell.set_layer(win, Gtk4LayerShell.Layer.BACKGROUND)
    Gtk4LayerShell.set_monitor(win, monitor)
    Gtk4LayerShell.set_exclusive_zone(win, -1)
    for edge in [Gtk4LayerShell.Edge.TOP, Gtk4LayerShell.Edge.BOTTOM, Gtk4LayerShell.Edge.LEFT, Gtk4LayerShell.Edge.RIGHT]:
        Gtk4LayerShell.set_anchor(win, edge, True)

    webview = WebKit.WebView()
    webview.connect("load-changed", on_load_changed, props_json)
    webview.load_uri(INDEX_HTML)
    webview.connect("web-process-terminated", lambda w, r: w.load_uri(INDEX_HTML))
    def _keep_alive():
        webview.evaluate_javascript("window.dispatchEvent(new Event('resize'));", -1, None, None, None, None, None)
        return True
    GLib.timeout_add_seconds(5, _keep_alive)
    win.set_child(webview)
    win.present()
    return win

def on_activate(app):
    props_json = load_props()
    display = Gdk.Display.get_default()
    monitors = display.get_monitors()
    windows = {}

    def sync_monitors(*args):
        current = {monitors.get_item(i) for i in range(monitors.get_n_items())}
        for mon in current:
            if mon not in windows:
                windows[mon] = create_bg_window(app, mon, props_json)
        for mon in list(windows):
            if mon not in current:
                windows.pop(mon).close()

    sync_monitors()
    monitors.connect("items-changed", sync_monitors)

app = Gtk.Application(application_id='org.example.asciieye', flags=Gio.ApplicationFlags.NON_UNIQUE)
app.connect('activate', on_activate)
app.run(None)
