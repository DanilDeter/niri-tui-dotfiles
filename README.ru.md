[English](README.md) | **Русский**

# Niri TUI Rice

Минималистичный клавиатурно-ориентированный TUI-райс для **Linux** (**Arch**, **Fedora**, **Debian / Ubuntu**) на базе композитора **Niri** с единым движком тем и собственным трёхколоночным Центром управления.


## Скриншоты

| Рабочий стол и живые обои | ControlCenter и Конструктор Waybar |
| :---: | :---: |
| ![Desktop](assets/main.png) | ![ControlCenter](assets/control_center.png) |

| Рабочий процесс (Firefox + Elio + Neovim) | Альтернативная тема (Amber CRT) |
| :---: | :---: |
| ![Workflow](assets/workflow.png) | ![Themes](assets/themes.png) |

* **Единый движок тем (`theme.toml` + `apply.py`)**: одна палитра управляет цветами Niri, Waybar, Kitty, Elio, Fuzzel, Mako, GTKLOCK, Vim/Neovim, Qt5/Qt6, Firefox (`textfox`), Vesktop (`system24`), экрана входа `Ly` `lsd` и живых обоев `asciieye`.
* **ControlCenter (`Mod+I`)**: трёхколоночный Центр управления с навигацией стрелками (`← / ↓ / ↑ / →`) и клавишами `h / j / k / l`:
  * **Визуал и Темы**: готовые пресеты (*Matrix Phosphor*, *Amber CRT*, *Cyber Cyan*, *Monochrome Paper*), точечная настройка любого HEX-цвета с возможностью **сохранения собственных полноценных тем**, прозрачность, анимации, отступы `gaps`, ширина окон, толщина рамок, **скругление углов, тени, фокус за мышью**, **менеджер шрифтов Nerd Fonts в 1 клик** и интерактивный **Конструктор Waybar** (`Shift + ←/→` или `Shift + H/L`).
  * **Дисплеи**: обзор и настройка разрешения, герцовки, масштаба и координат мониторов.
  * **Устройства**: скорость мыши, инверсия прокрутки, переключение раскладки XKB, микшер `wiremix`, умная сеть (`wlctl` для Wi-Fi / `nmtui` для Ethernet) и модульный Bluetooth `bluetui`.
  * **Система**: выбор режима обоев и центрального символа (`asciieye` / свои картинки `swww` / без обоев), таймер автоблокировки, профили питания, город погоды, дашборд ресурсов `sysdash`, **мгновенное переключение языка (`RU / EN`)**, быстрый бэкап в Git и **безопасное автообновление с GitHub**.
  * **Редакторы Window Rules и Keybinds (`Mod+/`)**: просмотр, создание и изменение правил окон и горячих клавиш прямо из TUI.
* **Модульность без Bloatware**: опциональные компоненты (`bluetui`, `swww`, `power-profiles-daemon`, `asciieye`) устанавливаются и удаляются в один клик при необходимости.

## Поддерживаемые ОС и оболочки

| Компонент | Уровень поддержки | Подробности |
| :--- | :--- | :--- |
| **Arch Linux** *(EndeavourOS, CachyOS)* | **Полная (из коробки)** | Автоустановка через `pacman` + AUR (`yay` / `paru`) |
| **Fedora / Debian / Ubuntu** | **Поддерживается** | Автоустановка в `install.sh` (`dnf` / `apt` + COPR/Cargo) + кросс-дистрибутивный слой `os_pkg.py` в `ControlCenter` |
| **Fish (`Tide`)** | **Полная синхронизация** | Стиль промпта Lean + 24-битный `LS_COLORS` |
| **Zsh (`Oh My Zsh` + `Powerlevel10k`)** | **Полная синхронизация** | Автогенерация `rice-env.sh` + Lean-тема P10k |
| **Bash / Brush** | **Поддерживается** | Автоматический `LS_COLORS` и переменные окружения |

## Модульный магазин TUI-приложений и умная погода

* **Архитектура без bloatware**: опциональные утилиты (`linecast`, `SkyCast`, `calinator`, `veet`, `kew`, `usbtree`, `tuistore`) не перегружают базовую установку — любую из них можно установить, запустить или удалить в 1 клик в разделе **ControlCenter → 7. Приложения и Модули**.
* **Двухуровневая погода (`WTHR`)**: при наведении на модуль погоды в Waybar всплывает компактная ASCII-карточка в стиле fastfetch (**SkyCast**), а по клику открывается полноценный интерактивный прогноз, радар, луна и карта неба (**linecast**).

## Быстрая установка

```bash
git clone https://github.com/DanilDeter/niri-tui-dotfiles.git ~/dotfiles
cd ~/dotfiles
./install.sh
```

## Основные горячие клавиши

| Комбинация | Действие |
| :--- | :--- |
| `Mod + Return` | Открыть терминал **Kitty** |
| `Mod + D` | Запустить лаунчер **Fuzzel** |
| `Mod + E` | Открыть файловый менеджер **Elio** |
| `Mod + W` | Открыть браузер **Firefox** |
| `Mod + I` | Открыть **ControlCenter** |
| `Mod + /` | Шпаргалка и редактор горячих клавиш |
| `Mod + Q` | Закрыть активное окно |
| `Mod + ← / →` или `Mod + H / L` | Переключение фокуса между окнами |
| `Mod + Shift + ← / →` или `Mod + Shift + H / L` | Перемещение окон влево/вправо |
| `Mod + Ctrl + ← / →` или `Mod + Ctrl + H / L` | Переключение рабочих столов |
| `Mod + Ctrl + Shift + ← / →` или `Mod + Ctrl + Shift + H / L` | Перенос окна на другой рабочий стол |
| `Mod + Alt + L` | Заблокировать экран (**gtklock**) |

## Использованные проекты и благодарности

* [niri](https://github.com/niri-wm/niri.git) — скроллируемый тайлинговый Wayland-композитор
* [Waybar](https://github.com/Alexays/Waybar.git) — настраиваемая системная панель для Wayland
* [Elio](https://github.com/sxelio/elio.git) — сверхбыстрый терминальный файловый менеджер (вдохновитель трёхколоночной навигации ControlCenter)
* [Kitty](https://github.com/kovidgoyal/kitty.git) — аппаратно-ускоренный эмулятор терминала
* [Textual](https://github.com/Textualize/textual.git) — TUI-фреймворк на Python, на котором написан `ControlCenter`
* [textfox](https://github.com/adriankarlen/textfox.git) — минималистичная TUI-тема для Firefox
* [Vimium C](https://github.com/gdh1995/vimium-c.git) — управление браузером с клавиатуры
* [Fuzzel](https://codeberg.org/dnkl/fuzzel.git) — быстрый Wayland-лаунчер приложений
* [Mako](https://github.com/emersion/mako.git) — минималистичный демон уведомлений
* [gtklock](https://github.com/jovanlanik/gtklock.git) — экран блокировки на GTK4
* [Ly](https://github.com/fairyglade/ly.git) — TUI-менеджер входа в систему
* [wiremix](https://github.com/tsowell/wiremix.git) — TUI-микшер звука для PipeWire
* [calinator](https://github.com/smanookian/calinator.git) — терминальный календарь
* [swww](https://github.com/LGFae/swww.git) — демон обоев для Wayland
* [bluetui](https://github.com/pythops/bluetui.git) — TUI-менеджер Bluetooth
* [xdg-desktop-portal-termfilechooser](https://github.com/GermainZ/xdg-desktop-portal-termfilechooser.git) — системные диалоги выбора файлов через Elio
* [asciieye](https://github.com/excepterr/asciieye.git) — Живые ASCII обои
* [system24](https://github.com/refact0r/system24.git) — TUI-тема для Vesktop / Vencord с автосинхронизацией палитры
* [linecast](https://github.com/ashuttl/linecast.git) — интерактивный прогноз погоды, радар, луна и звёздное небо в терминале
* [SkyCast](https://github.com/prosto-chuvak/SkyCast.git) — карточка погоды в стиле fastfetch для всплывающей подсказки Waybar
* [wlctl](https://github.com/aashish-thapa/wlctl.git) — современный TUI-менеджер Wi-Fi для Wayland
* [veet](https://github.com/swadhinbiswas/veet.git) — умный деинсталлятор программ и остаточных конфигов
* [kew](https://github.com/ravachol/kew.git) — минималистичный терминальный аудиоплеер
* [usbtree](https://github.com/gnomeria/usbtree.git) — инспектор дерева и нагрузки шины USB
* [tuistore](https://github.com/Gheat1/tuistore.git) — каталог из 800+ TUI-приложений

## Разработка и архитектура

* **Идея, дизайн и тестирование:** DanilDeter
* **Программирование и архитектура скриптов:** **Gemini 4 Hydrogen**
