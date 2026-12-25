# Dead Cells v1.0 Mod Manager
I plan to redesign the README later. -----------------

**[See all mods](MODS.md)**

A mod pack for **Dead Cells v1.0** (GOG or Steam) with a simple graphical manager:
bug fixes, quality of life, balance tweaks, reworks and a few extras, 100+ mods
you can turn on and off one at a time or with presets.

It ONLY works on v1.0. Steam needs version 0.11.0 or newer of the mod manager.
No game files are included. The manager patches your own copy of the game.

### How to use the modpack:
## First, get Dead Cells v1.0

On Steam:

1. Right-click Dead Cells in your library and open **Properties > Betas**.
2. Pick **v1.0** in the list and wait for the download (about 440 MB).
3. **Linux / Steam Deck only:** also open **Properties > Compatibility**, tick
   **Force the use of a specific Steam Play compatibility tool** and pick a Proton
   version. Steam then downloads the Windows version, which the mods need.

To find the game folder, right-click Dead Cells and pick **Manage > Browse local files**.

On GOG, v1.0 is no longer offered. It only works if you still have an old v1.0 installer.

**Back up your saves first** if you have played a newer version. Saves from newer
versions are untested with v1.0, and Steam Cloud can overwrite your newer saves.
To go back later, pick **None** in the Betas list.

## Install

1. Download the zip for your system from **Releases** (marked as tags for now as there's only prereleases):
   - Windows: `DeadCellsModManager-windows.zip` (comes with its own Python, nothing to install)
   - Linux / Steam Deck: `DeadCellsModManager-linux.zip` (needs Python 3.8+)
2. Unzip it into your Dead Cells game folder (the one with `deadcells.exe`).
3. Run `Start Mod Manager.bat` (Windows) or `Start Mod Manager.sh` (Linux).
   A window opens.
4. Pick a preset, or turn mods on one by one, then start the game as usual.

The first time you change anything, the manager saves a backup of the original game
files. **Restore backup** puts them back.

## Updating

The manager checks for updates each time you start it. If a new version is available, a popup asks if you want to update. It only connects to GitHub to check for and download releases.

## Known bugs

- YOLO rarely doesn't lock itself when you activate it.
