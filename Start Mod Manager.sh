#!/bin/sh
# Dead Cells v1.0 Mod Manager - opens the graphical mod manager (Linux).
# Needs Python 3.8 or newer, which almost every Linux system already has.
cd "$(dirname "$0")" || exit 1
for py in python3 python; do
    if command -v "$py" >/dev/null 2>&1; then
        exec "$py" deadcells_mod_gui.py "$@"
    fi
done
msg="Python 3 was not found. Install it with your package manager (for example: sudo apt install python3)."
echo "$msg"
command -v zenity >/dev/null 2>&1 && zenity --error --text="$msg"
command -v kdialog >/dev/null 2>&1 && kdialog --error "$msg"
exit 1
