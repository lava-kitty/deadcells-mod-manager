# Dead Cells v1.0 Mod Manager
A Dead Cells v1.0 overhaul containing 160+ changes, created to fix every single problem, while keeping the lean, focused feel of v1.0. No new fancy weapons or skills, just perfection of v1.0's established mechanics.

Designed to accommodate both veteran and brand new players.\
(The pack also has some low BC specific changes!)

## Why v1.0?
Modern Dead Cells went a completely different direction over the years compared to its release version. No more DR, no more timed door scrolls, and tons of new enemies and crossover weapons without respect to original v1.0's style. 

So much has changed, and modern v3.5 just didn't click with me like v1.0. This pack's goal is to bring v1.0 to what it could've been had the developers focused their time on the original feeling of the game.

## Most notable changes for playing:
### Fixed enemy attack hitboxes
In vanilla, attacking an enemy delays their hitbox randomly between 0.0-0.1s, **but doesn't delay the animation**; leading to unfair phantom hits. In this pack, that's completely fixed. (Still a thing in modern by the way.)

### You can now cancel an attack at ***any*** time into a shield or a roll.
In vanilla, weapons have a very small amount of time at the end of their attacks where you can't act. It's only a few frames, so you can't predict it; you have to play safer to compensate.

### Massive Rally buff. *(orange bar after taking damage)*

The Rally merge window has been extended from 0.6s to 0.8s to significantly more often allow multihit attacks to extend your window, instead of erasing the previous bar.

Some trivia: The Rally bar ticks down at 8% of your max HP/s. It's always been like that. For every single version in Dead Cells history. But the wikis and guides have gotten that wrong for literal years for something that takes like... about a minute to fact check.\
(They say the Rally bar ticks down at 30%/s when it's 8%/s)

### OSP (one-shot-protection) now has multi-hit protection.
Taking a second hit while in the Rally merge window still activates OSP even while below 25% HP.\
(e.g. 80% > 19% > 1%, and your Rally bar still is ticking down from 80%)

You also get a very small amount of invisible invincibility frames when OSP activates. (0.8s)

### Overall:
Those four changes encourage much more aggressive play.

If you trust your controls, you won't play scared.

Taking massive hits is not nearly as detrimental when aggression gets your HP back.

No more unfair deaths from combos bypassing OSP.

## Clip showcase:
A clip where this pack led to a "How did I survive that?" moment instead of an anticlimactic death:

https://github.com/user-attachments/assets/a42945e1-4bc2-4bb4-8af7-a79837ca647a

**First occurrence of mods shown in this clip:**
- **0:02** - Roll during attacks at any time. (Mod #2)
- **0:09** - YOLO saves you from curses. (Mod #16)
- **0:09** - YOLO replenishes OSP and places you at 25% + 1 HP. (Mod #5)
- **0:09** - YOLO can be picked at any shop and stays permanently used up after activation. (Mod #35)
- **0:13** - Downward smashes refresh roll cooldown (you can cancel downward smashes with rolls, which is what you saw). (Mod #68)
- **0:14** - YOLO revive forcefield lasts 6s instead of 3s. (Mod #72)
- **0:20** - OSP multi-hit protection. (Got hit at 19% HP and didn't die) (Mod #14)
- **0:20** - 0.8s Rally merge window, that fed into #14. (Mod #48)
- **0:23** - The health bar flashes when OSP is offline. (Mod #4)
- **0:32** - OSP is restored after getting 10 kills, instead of waiting 45s. (Mod #11)

**Equipment Screen at the end:**
- Spite Sword description changed to "recoverable health" instead of "recently taken damage" for clarity. (Mod #152)
- Cursed-chest items now give +40% damage dealt and +40% damage taken. (Mod #108)
- Skills have their +damage taken affixes halved. (Mod #121)
- Status effect affix damage numbers rebalanced (before, bleeding got hardly anything). (Mod #122)
- New amulet affix reduces damage from traps by 40%, replacing invisibility after not attacking. (Mod #40)
- Melee now gives DPS for each enemy targeting you, instead of a flat amount when near 2+ enemies. (Mod #61)
- Added a Progress button to the pause menu so you can access the Scribe anywhere. (Mod #126)

**[See all mods](MODS.md)**

### Don't like a specific change?
You may disable any specific combination of mods you like. There's also presets if you want a more vanilla feel. (Though you'd be missing out!)

## Anti-wiki philosophy: An overhaul to the Scribe.
The Scribe now tells you how to get missing upgrades & blueprints.

Spoiler free; the menu only tells you about missing upgrades & blueprints once you can physically access them on your save.\
(e.g. you've been to the biome with the hidden blueprint.) You don't need to tab out to some wiki anymore.

<img width="3356" height="1883" alt="image" src="https://github.com/user-attachments/assets/4683aa9d-5ba6-42e6-a811-25c02a0eaa45" />

*Scribe screen on a brand new save, with only a Zombie killed.*

**OSP is now a transparent game mechanic, and now you need to unlock it.** No spoilers...!\
(You get it early, all you need is the Vine Rune.)

## How to use?

### 1. First, back up your saves

First, back up your saves, if you have played a newer version. Saves from v1.0 aren't compatible with v3.5, and vice versa. Steam Cloud can also overwrite your newer saves. (You can also turn Steam Cloud off, but you might accidentally delete your save later.)
To go back later, pick **None** in the Betas list.

To find your saves, press **Win+R** and paste in this command:
```
powershell -c "ii ((gp HKCU:\Software\Valve\Steam).SteamPath+'\userdata\*\588650\remote')"
```
It opens File Explorer where your saves are.

### 2. Then, get Dead Cells v1.0

On Steam:

1. Right-click Dead Cells in your library and open **Properties > Game Versions & Betas**.
2. Pick **v1.0** in the list and wait for the download (about 440 MB).
3. **Linux / Steam Deck only:** also open **Properties > Compatibility**, tick
   **Force the use of a specific Steam Play compatibility tool** and pick a Proton
   version. Steam then downloads the Windows version, which the mods need.

To find the game folder, right-click Dead Cells and pick **Manage > Browse local files**.

On GOG, v1.0 is no longer offered. It only works if you still have an old v1.0 installer.

### 3. Install

1. Download the zip for your system from the [Releases page](../../releases) (they are all prereleases for now):
    - Windows: `DeadCellsModManager-windows.zip` (comes with its own Python, nothing to install)
    - Linux / Steam Deck: `DeadCellsModManager-linux.zip` (needs Python 3.8+)
2. Open your Dead Cells game folder. In Steam, right-click **Dead Cells** in your library, then
   **Manage** > **Browse local files**. On Steam Deck, do this in Desktop Mode.
   You are in the right folder if you see `deadcells.exe`.
3. **Unzip the download into that folder.**
4. Run `Start Mod Manager.bat` (Windows) or `Start Mod Manager.sh` (Linux).
   A window opens.
5. Pick a preset, or turn mods on one by one, then start the game as usual.

The first time you change anything, the manager saves a backup of the original game
files. **Restore backup** puts them back.

### 4. Pick your preset!
<img width="863" height="916" alt="image" src="https://github.com/user-attachments/assets/8e1643f2-732d-4ebe-962b-3e7b45972eea" />

## Updating

The manager checks for updates each time you start it. If a new version is available, a popup asks if you want to update. It only connects to GitHub to check for and download releases.

## Known bugs

- YOLO rarely doesn't lock itself when you activate it (and frees up itself to allow you to pick another mutation). I have trouble reproducing it, so it's not a major issue.

## Small disclaimer:
Much of the coding of this pack was assisted by AI, but hundreds of hours of design and playtesting has gone into it. Found a bug? Please report it!
