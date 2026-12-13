#!/usr/bin/env bash

confirm() {
    local action="$1"
    ans=$(printf "Нет\nДа, %s" "$action" | fuzzel --dmenu --prompt="Подтвердить? > " --lines=2 --width=28)
    [[ "$ans" == Да* ]]
}

options="Заблокировать\nУйти в сон\nВыйти из Niri\nПерезапустить\nВыключить"
chosen=$(echo -e "$options" | fuzzel --dmenu --prompt="PWR > " --lines=5 --width=26)

case "$chosen" in
    *"Заблокировать")
        /home/danil/.config/gtklock/lock.sh
        ;;
    *"Уйти в сон")
        systemctl suspend
        ;;
    *"Выйти из Niri")
        confirm "выйти из Niri" && niri msg action quit --skip-confirmation
        ;;
    *"Перезапустить")
        confirm "перезапустить" && systemctl reboot
        ;;
    *"Выключить")
        confirm "выключить" && systemctl poweroff
        ;;
esac
