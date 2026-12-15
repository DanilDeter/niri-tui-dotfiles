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

set -x LS_COLORS 'di=38;2;127;223;127:ln=38;2;77;232;216:ex=38;2;127;223;127;1:bd=38;2;108;175;135:cd=38;2;108;175;135:so=38;2;108;175;135:pi=38;2;108;175;135:or=38;2;255;77;77:su=38;2;255;77;77:sg=38;2;255;77;77:st=38;2;255;200;87:tw=38;2;108;175;135:ow=38;2;108;175;135'
set -gx LS_COLORS 'di=38;2;127;223;127:ln=38;2;77;232;216:ex=38;2;127;223;127;1:bd=38;2;108;175;135:cd=38;2;108;175;135:so=38;2;108;175;135:pi=38;2;108;175;135:or=38;2;255;77;77:su=38;2;255;77;77:sg=38;2;255;77;77:st=38;2;255;200;87:tw=38;2;108;175;135:ow=38;2;108;175;135'
set -gx NEWT_COLORS 'root=green,black;window=green,black;border=green,black;shadow=black,black;title=brightgreen,black;button=black,green;actbutton=black,brightgreen;listbox=green,black;actlistbox=black,green;actsellistbox=black,brightgreen;textbox=green,black;acttextbox=brightgreen,black;entry=brightgreen,black;label=green,black;checkbox=green,black;actcheckbox=black,green'
alias rice-apply="python3 ~/dotfiles/apply.py"

function rice-edit
    set -l ed (command -v nvim micro vim nano | head -n 1)
    $ed ~/dotfiles/theme.toml
end

# Автообновление кэша сегмента pwd в Tide при смене темы
function _sync_tide_pwd --on-variable tide_pwd_color_home
    functions -e _tide_item_pwd 2>/dev/null
    source (functions --details _tide_item_pwd) 2>/dev/null
end

function babel
    if test (count $argv) -gt 0
        babelfish-shell < $argv[1] | source
    else
        babelfish-shell | source
    end
end

