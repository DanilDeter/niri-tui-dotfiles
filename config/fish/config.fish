if status is-interactive
    # Commands to run in interactive sessions can go here

end

function nodaprep
    ollama serve &>/dev/null &
    python3 ~/fix-main.py &>/dev/null &
    python3 ~/ollama-search-proxy.py &>/dev/null &
    python3 ~/Noda-chat/noda-web.py &>/dev/null &
    echo "Фоновые сервисы Ноды запущены."
end

set -U tide_character_color '#7fdf7f'
set -U tide_character_color_failure '#ff4d4d'
set -U tide_pwd_color_dirs '#7fdf7f'
set -U tide_pwd_color_anchors '#a5f0a5'
set -U tide_pwd_color_truncated_dirs '#2d5f2d'
set -U tide_git_color '#7fdf7f'
set -U tide_cmd_duration_color '#ffc857'
set -U tide_status_color '#7fdf7f'
set -U tide_status_color_failure '#ff4d4d'
set -x LS_COLORS 'di=38;2;127;223;127:ln=38;2;77;232;216:ex=38;2;127;223;127;1:bd=38;2;108;175;135:cd=38;2;108;175;135:so=38;2;108;175;135:pi=38;2;108;175;135:or=38;2;255;77;77:su=38;2;255;77;77:sg=38;2;255;77;77:st=38;2;255;200;87:tw=38;2;108;175;135:ow=38;2;108;175;135'
set -gx LS_COLORS 'di=38;2;127;223;127:ln=38;2;77;232;216:ex=38;2;127;223;127;1:bd=38;2;108;175;135:cd=38;2;108;175;135:so=38;2;108;175;135:pi=38;2;108;175;135:or=38;2;255;77;77:su=38;2;255;77;77:sg=38;2;255;77;77:st=38;2;255;200;87:tw=38;2;108;175;135:ow=38;2;108;175;135'
set -gx NEWT_COLORS 'root=green,black;window=green,black;border=green,black;shadow=black,black;title=brightgreen,black;button=black,green;actbutton=black,brightgreen;listbox=green,black;actlistbox=black,green;actsellistbox=black,brightgreen;textbox=green,black;acttextbox=brightgreen,black;entry=brightgreen,black;label=green,black;checkbox=green,black;actcheckbox=black,green'
alias rice-apply="python3 ~/dotfiles/apply.py"

function rice-edit
    set -l ed (command -v nvim micro vim nano | head -n 1)
    $ed ~/dotfiles/theme.toml
end
