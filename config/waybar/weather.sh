#!/usr/bin/env bash
export PATH="$HOME/.local/bin:$HOME/.cargo/bin:$PATH"

CITY=$(grep -E '^city[[:space:]]*=' "$HOME/dotfiles/theme.toml" 2>/dev/null | cut -d'"' -f2)

if [ "$1" = "--popup" ]; then
    if command -v linecast >/dev/null 2>&1; then
        if [ -n "$CITY" ] && [ "$CITY" != "auto" ]; then
            linecast location "$CITY" >/dev/null 2>&1 || true
        fi
        case "${LC_ALL:-$LANG}" in ru*) linecast language ru >/dev/null 2>&1 || true ;; esac
        exec linecast weather
    else
        echo "linecast is not installed yet (install it in ControlCenter -> Apps & Modules)"
        curl -s "wttr.in/${CITY}?lang=ru" || curl -s "wttr.in/?lang=ru"
        read -n 1 -s -r -p "Press any key..."
        exit 0
    fi
fi

# Получаем короткую строку для панели
SHORT=$(curl -sf "wttr.in/${CITY}?format=%t" 2>/dev/null | tr -d '+')
[ -z "$SHORT" ] && SHORT="N/A"
TEXT="WTHR ${SHORT}"

# Если установлен skycast — берём ASCII-карточку погоды для tooltip, иначе запасной прогноз wttr.in
if command -v SkyCast >/dev/null 2>&1; then
    if [ -n "$CITY" ] && [ "$CITY" != "auto" ]; then
        TIP=$(SkyCast -c "$CITY" 2>/dev/null | sed -r 's/\x1B\[[0-9;]*[mK]//g')
    else
        AUTO_CITY=$(curl -sf "wttr.in/?format=%l" 2>/dev/null | cut -d',' -f1)
        TIP=$(SkyCast -c "${AUTO_CITY:-Moscow}" 2>/dev/null | sed -r 's/\x1B\[[0-9;]*[mK]//g')
    fi
else
    TIP=$(curl -sf "wttr.in/${CITY}?format=%l:+%C+%t+(feels+like+%f)\nWind:+%w+%20Humidity:+%h" 2>/dev/null)
fi
[ -z "$TIP" ] && TIP="Click to open interactive forecast (linecast)"

python3 -c 'import json, sys; print(json.dumps({"text": sys.argv[1], "tooltip": sys.argv[2]}))' "$TEXT" "$TIP"
