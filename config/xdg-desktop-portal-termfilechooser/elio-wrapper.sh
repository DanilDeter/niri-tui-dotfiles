#!/usr/bin/env bash
set -e

multiple="$1"
directory="$2"
save="$3"
path="$4"
out="$5"

# Если программа (например Steam) передала пустой путь — открываем домашнюю папку
if [ -z "$path" ] || [ ! -e "$path" ]; then
    path="$HOME"
fi

if [ "$save" = "1" ]; then
    kitty --class tui-wide -e elio --chooser-file "$out" --save-as "$path"
else
    kitty --class tui-wide -e elio --chooser-file "$out" "$path"
fi
