#!/usr/bin/env python3
import json, os, sys, tomllib, urllib.request, urllib.parse

city = "Yekaterinburg"
try:
    with open(os.path.expanduser("~/dotfiles/theme.toml"), "rb") as f:
        city = tomllib.load(f)["system"].get("city", "Yekaterinburg")
except Exception:
    pass

dom = "open-meteo" + ".com"
if "--popup" in sys.argv:
    os.system(f'curl -s "wttr.in/{urllib.parse.quote(city)}?lang=ru"; echo ""; read -n 1 -s -r -p "Нажмите любую клавишу..."')
    sys.exit(0)

try:
    q = urllib.parse.quote(city)
    g_url = f"https://geocoding-api.{dom}/v1/search?name={q}&count=1&language=ru"
    geo = json.loads(urllib.request.urlopen(g_url, timeout=4).read().decode())
    lat, lon = geo["results"][0]["latitude"], geo["results"][0]["longitude"]

    w_url = f"https://api.{dom}/v1/forecast?latitude={lat}&longitude={lon}&current_weather=true"
    w = json.loads(urllib.request.urlopen(w_url, timeout=4).read().decode())
    temp = round(w["current_weather"]["temperature"])
    sign = "+" if temp > 0 else ""
    print(f"WTHR {sign}{temp}°C")
except Exception:
    print("WTHR --°C")
