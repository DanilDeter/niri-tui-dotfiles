#!/usr/bin/env bash
set -e

multiple="$1"
directory="$2"
save="$3"
path="$4"
out="$5"

cmd="yazi"
termcmd="${TERMCMD:-kitty --class tui-filechooser}"

if [ "$save" = "1" ]; then
    created_temp=0
    # Если программа передала папку вместо пути к файлу — подставляем имя output.gcode / saved_file
    if [ -d "$path" ]; then
        path="${path%/}/output_file"
    fi
    if [ -n "$path" ] && [ ! -e "$path" ]; then
        mkdir -p "$(dirname "$path")"
        touch "$path"
        created_temp=1
    fi

    $termcmd -e $cmd --chooser-file="$out" "$path"

    if [ "$created_temp" = "1" ] && [ -f "$path" ] && [ ! -s "$path" ]; then
        rm -f "$path"
    fi
elif [ "$directory" = "1" ]; then
    $termcmd -e $cmd --cwd-file="$out" "$path"
else
    $termcmd -e $cmd --chooser-file="$out" "$path"
fi
