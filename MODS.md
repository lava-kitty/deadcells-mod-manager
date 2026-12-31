# All mods

187 mods, sorted by type. Click a mod to see what it changes.

- [Bug Fixes](#fixes) (11)
- [Bug Fixes + Balance](#fixbal) (12)
- [Quality of Life](#qol) (33)
- [QoL + Balance](#qolbal) (17)
- [Gameplay Tweaks](#tweaks) (83)
- [Major Changes & Reworks](#changes) (23)
- [Cheats](#cheats) (5)
- [Extras](#extras) (3)

<a id="fixes"></a>

## Bug Fixes

Repairs something broken in vanilla. Doesn't change balance.

<details><summary><b>Item Card Counts +100% Damage</b> (#130)</summary>

**Before**

'+100% damage inflicted' is left out of the DPS / damage number on skills and shields. Weapons count it only once, even with two copies.

**With the mod**

The number and the '+X% damage' line on the card include every '+X% damage inflicted' affix on the item. Damage dealt doesn't change.

</details>

<details><summary><b>Combo Counts Once</b> (#202)</summary>

**Before**

If your Brutality changes while Combo is active, the next kill creates a duplicate Combo buff (showing 2 on the overhead icon) without adding extra damage.

**With the mod**

Kills now replace the existing Combo buff instead of stacking a duplicate.

</details>

<details><summary><b>Mutation Tooltip Fixes</b> (#36)</summary>

**Before**

Gastronomy's description says food healing increases by 200%, even though the actual bonus is +100%.

Emergency Triage says flask speed increases by 300%, when it actually increases by 200%.

**With the mod**

Gastronomy now says 100%. The actual bonus is unchanged.

Emergency Triage now says 200%.

</details>

<details><summary><b>Malaise Survives Reloading</b> (#95)</summary>

**Before**

Malaise isn't saved, so quitting and reloading resets it to 0/10.

**With the mod**

Reloading restores the Malaise count you had when the game saved.

</details>

<details><summary><b>Scrolls No Longer Go Missing</b> (#195)</summary>

**Before**

If a scroll fails to fit in its assigned room, the game discards it, leaving the biome short a scroll.

**With the mod**

Retries placement in other rooms until the scroll fits (up to 100 attempts), matching v1.2.

</details>

<details><summary><b>Ossuary Lever Music Doesn't Restart</b> (#109)</summary>

**Before**

After pulling the Ossuary lever, entering each side-area door for the first time restarts the biome music from the beginning.

**With the mod**

The music keeps playing smoothly through those doors.

</details>

<details><summary><b>Offline Daily Challenge Mode</b> (#19)</summary>

**Before**

Entering the Daily Challenge door tries to connect to Motion Twin's dead v1.0 seed server, throws a connection error, and kicks you to the title screen.

**With the mod**

Bypasses the online check, generates an offline Daily Challenge run, and disables leaderboard submission.

</details>

<details><summary><b>Reloading a Save Keeps Your Exact HP</b> (#54)</summary>

**Before**

Loading a run re-applies scrolls one at a time and rounds HP down at each step, shaving a few HP off every time you reload.

**With the mod**

Loading recalculates HP once with all scrolls applied and rounds to the nearest point, keeping your saved HP intact.

</details>

<details><summary><b>Scribe Stat Tracking Fixes</b> (#71)</summary>

**Before**

After beating Hand of the King, the exit cutscene saves and starts the next run before adding +1 to "Games finished", so the stat stays at 0 forever.

Only cells spent on Collector blueprints count toward the "Cells spent" stat, ignoring Legendary Forge investments.

Restarting a run from the pause menu discards your carried cells without adding them to the "Cells lost" stat.

**With the mod**

Adds +1 to "Games finished" before saving so wins are recorded properly.

Every cell put into the Legendary Forge now adds +1 to "Cells spent".

Restarting from the pause menu adds your carried cells to "Cells lost", the same as dying.

</details>

<details><summary><b>Early Restarts Don't Count as Runs</b> (#154)</summary>

**Before**

Restarting before you leave the first room of Prisoners' Quarters still counts as a run in your stats.

**With the mod**

A run only counts once you leave the first room of Prisoners' Quarters, the moment your Boss Cells are locked in.

</details>

<details><summary><b>Shorter Freeze When Saving</b> (#175)</summary>

**Before**

Transitioning between areas briefly freezes the game while it heavily compresses the save file and minimap image.

**With the mod**

Uses lighter compression for the save file and minimap image, shortening the compression time from \~285 ms to \~23 ms. Save files are about 40 KB larger and still work without this mod.

</details>

<a id="fixbal"></a>

## Bug Fixes + Balance

Repairs a vanilla bug, but the fix may slightly alter balance.

<details><summary><b>Shield Bomb Parry Mobility (Bug Fix)</b> (#20)</summary>

**Before**

Parrying a bomb reflects it, but a bug leaves your controls locked for 0.37s afterward.

**With the mod**

Parrying a bomb no longer locks your controls, so you can move right away or parry bombs back to back.

</details>

<details><summary><b>Assault Shield Dash Parry Fixes</b> (#52)</summary>

**Before**

Tapping Assault Shield can dash you past an enemy before contact registers, letting their swing hit your back and miss the parry.

Every frame the Assault Shield dash touches an enemy, it zeroes their velocity. Charging attacks that only deal damage while moving (like Conjunctivius tentacle sweeps) turn off on contact, leaving you stuck on them with no parry.

At very high speed (like many Velocity stacks) the dash can jump right past an enemy without hitting them.

Each enemy the dash hits makes it 30% shorter, and its parry window too.

**With the mod**

Attacks from behind also hit the shield during an Assault Shield dash, so dashing through a swinging enemy still parries. This makes dashing through enemies that can't be pushed more lenient.

The Assault Shield dash no longer zeroes out charging enemies' movement, so parrying them works properly.

The dash hits and pushes every enemy on its way, no matter how fast you are.

Hitting enemies no longer shortens the dash or its parry window. It still slows you down.

</details>

<details><summary><b>Rampart Parry Forcefield Always Lasts 3s</b> (#78)</summary>

**Before**

Rampart's parry forcefield shrinks after 5 parries on the same enemy and drops to 0.6s whenever the parry's counter hit kills the attacker.

**With the mod**

Rampart's parry forcefield always lasts the full 3s, matching modern Dead Cells.

</details>

<details><summary><b>Parried Inquisitor Bolts Go Through Walls</b> (#151)</summary>

**Before**

Parrying a wall-piercing projectile (like an Inquisitor bolt) stops it on walls instead of letting it keep passing through.

**With the mod**

Parried projectiles keep their ability to pass through walls, including the extra bolts spawned by the Parry Shield. They don't reflect towards the enemy, unlike modern.

</details>

<details><summary><b>Damage Reduction Applies Properly to Weak Hits</b> (#106)</summary>

**Before**

Incoming damage is clamped to a minimum of 1 before tier scaling, so stacked reductions (projectile resist, shield block) barely work against weak hits like Conjunctivius's spikes.

**With the mod**

Removes the minimum-1 floor before tier scaling so all reductions apply in full.

</details>

<details><summary><b>Disengagement Forcefield Fix &amp; 25% Activation Threshold</b> (#6)</summary>

**Before**

Lethal hits drop you to 0 HP before OSP sets you to 1 HP. Buffs can't apply at 0 HP, so Disengagement goes on cooldown without granting its shield.

It also only triggers below 20% HP, leaving a 20%-25% gap where OSP is gone without a shield.

**With the mod**

The 6s forcefield now triggers when OSP activates, and its threshold moves from 20% to 25% max HP.

</details>

<details><summary><b>Rally Bar Bug Fixes</b> (#56)</summary>

**Before**

Getting hit within 0.6s of a parry gives no Rally bar, because the parry counts as a 0-damage hit that breaks the merge check.

The orange Rally bar keeps draining during door transitions, teleports, and other cutscenes.

Anything that recalculates your max HP (picking up or swapping gear, grabbing scrolls, killing a Hunter's Grenade elite) wipes out your orange Rally bar.

**With the mod**

Taking a hit right after a parry starts a normal Rally bar. Hits on an active Rally bar still merge as usual.

The Rally bar pauses during cutscenes and resumes draining once you regain control.

Your Rally bar stays intact and scales proportionally with your new max HP.

**Needs** Hide Twitch Mode From Title Menu (#143)

</details>

<details><summary><b>Combat Telegraph Desync Fixes (Enemy Hitbox Delays &amp; Boss Parry Animation Snap)</b> (#3)</summary>

**Before**

Any damage (including DoT ticks) randomly delays an enemy's active attack hitbox by 0.0-0.1s without slowing the animation, causing phantom hits after the swing ends. 
(Still an issue in modern v3.5! Though, DoT doesn't delay it anymore.)

Parrying a stun-immune boss like Hand of the King still fires a 0s stun reaction, snapping him to idle before his next swing.

**With the mod**

Enemy attack hitboxes stay synced to their animations. Parrying no longer breaks animations on stun-immune enemies.

</details>

<details><summary><b>Accurate '!' Attack Warning on Slowed Enemies</b> (#27)</summary>

**Before**

The '!' warning appears with 0.32s of un-slowed charge time left, making it come out way too early on slowed enemies.

**With the mod**

The '!' warning now accounts for slow and appears 0.32 real seconds before the attack lands.

</details>

<details><summary><b>Hand of the King Shield Charge Parry Fix</b> (#39)</summary>

**Before**

Parrying Hand of the King's shield charge puts a 1.7s hit lockout on you. Follow-up bashes during that window have no active hitbox to parry, so your shield whiffs while he still shoves you along (often into the spikes).

**With the mod**

The lockout clears each time he bounces off a wall, so every bash is a real attack you can either parry or get hit by once.

</details>

<details><summary><b>Rooted Cannibal's First Slash Hits</b> (#176)</summary>

**Before**

A Cannibal's first slash only damages you on direct contact on the enemy. Rooted Cannibals can't move (to jump into you), so you whiff your shield and get hit by the second slash.

**With the mod**

The first slash now hits and can be parried, with the same reach as the second slash. Unrooted Cannibals are unchanged.

</details>

<details><summary><b>Scrolls Always Reset Skill Cooldowns</b> (#180)</summary>

**Before**

Picking up a scroll doesn't reliably reset skill cooldowns. Opening the pause menu or swapping an item can restore an old cooldown (sometimes longer than what remained), and tri-scrolls never reset them.

**With the mod**

Every scroll immediately resets both skill cooldowns.

</details>

<a id="qol"></a>

## Quality of Life

Pure convenience and interface. Doesn't change balance.

<details><summary><b>Hold Down to Skip Auto Ledge Grab &amp; Wall Cling</b> (#42)</summary>

**Before**

Jumping or falling next to a ledge automatically grabs it, and touching a wall with the Spider Rune automatically clings to it, with no way to drop past.

**With the mod**

Holding Down disables auto ledge-grabbing and wall-clinging. Holding Down while already clinging to a wall drops you off it.

</details>

<details><summary><b>No Ladder Grab Cooldown After Spider Rune Wall Jump</b> (#51)</summary>

**Before**

Jumping off a Spider Rune wall cling triggers the same 0.25s grab cooldown as jumping off a ladder, blocking you from catching a ladder, vine, or chain right away.

**With the mod**

Removes that grab cooldown after Spider Rune wall jumps. Ladder jumps keep it.

</details>

<details><summary><b>Jump Right After Being Pulled Up</b> (#203)</summary>

**Before**

Pressing jump during a platform snap-up or ledge mantle is dropped instead of queued. Jumping late during a low-ledge hop consumes your double jump. After a snap-up, subsequent snap-ups are locked out for 0.5s, and a double jump ending inside a platform leaves you hanging briefly before snapping up.

**With the mod**

Buffers jump inputs during platform snap-ups and mantling so you jump the instant you finish. Jumping during a low-ledge hop preserves your double jump, jumping or double jumping clears the snap-up cooldown immediately, and double jumps ending inside a platform snap up without delay.

</details>

<details><summary><b>Rebindable Homunculus Rune</b> (#112)</summary>

**Before**

The Homunculus Rune key can't be rebound in the Controls menu even though the engine supports it.

**With the mod**

Adds a Homunculus Rune binding row (keyboard and gamepad) under Heal in the Controls menu.

</details>

<details><summary><b>Moving Beats Crouching</b> (#200)</summary>

**Before**

Holding Down forces a crouch and stops you even while holding Left or Right.

**With the mod**

Holding Down with Left or Right lets you keep running. Holding Down alone still crouches.

</details>

<details><summary><b>Spite Sword Tooltip Clarity</b> (#152)</summary>

**Before**

Spite Sword says "Inflicts a critical hit if you have recently taken damage", even though it actually triggers during Rally.

**With the mod**

Spite Sword says "Inflicts a critical hit while you have recoverable health", for better clarity.

</details>

<details><summary><b>Fire Blast Shows Its Burn DPS</b> (#182)</summary>

**Before**

Fire Blast only says "Burns enemies and the ground nearby" with no damage or duration numbers.

**With the mod**

Displays its burn DPS along with enemy and ground burn durations, scaling with your scrolls.

</details>

<details><summary><b>Hunter's Grenade Blueprint Target Icon</b> (#137)</summary>

**Before**

Nothing marks which enemies can still drop a blueprint for Hunter's Grenade.

**With the mod**

While carrying Hunter's Grenade, a blue orb floats above every enemy that still has an unowned blueprint.

**Needs** Hide Twitch Mode From Title Menu (#143)

</details>

<details><summary><b>Parry Shield Standard Blue Arc &amp; Sound</b> (#135)</summary>

**Before**

Parry Shield has no blue parry arc and plays a softer, different sound than other shields.

**With the mod**

Gives Parry Shield the same blue arc and parry sound as other shields.

</details>

<details><summary><b>Affixes Show Poison, Bleed &amp; Burn DPS</b> (#188)</summary>

**Before**

Poison, bleed, and burn affixes don't show how much damage they deal.

**With the mod**

Displays single-stack DPS for that item and your current stats, e.g. "Poisons the enemy (14 DPS)". A "+" indicates the damage scales up against tougher enemies.

**Needs** +Damage Affixes Boost Damage over Time (#97), Half Damage Taken Penalty on Skills &amp; Shields (#121)

</details>

<details><summary><b>Low-HP Warnings at 25%, Synced with OSP (Health Bar Flash, Blood &amp; Injured Run)</b> (#4)</summary>

**Before**

The health bar flashes and your hero bleeds and uses the injured run below 33% HP, even though One-Shot Protection stops working below 25% HP.

**With the mod**

Your hero bleeds and uses the injured run below 25% HP, and the health bar flashes whenever OSP isn't available.

</details>

<details><summary><b>Scroll Default Selection (Highest Primary Stat)</b> (#15)</summary>

**Before**

Picking up a scroll always highlights Brutality first.

**With the mod**

Picking up a scroll highlights your highest stat by default, or whichever stat gives the most max HP on off-stat Dual Scrolls (so you can mash confirm).

</details>

<details><summary><b>Turn Legendary Forge +/++/S Off for a Run</b> (#24)</summary>

**Before**

Once you buy a Legendary Forge level, it always applies with no way to turn off +, ++, or S drops.

**With the mod**

Turn levels on or off with Activate (default R) in Progress > Legendary Forge, from the Pause menu or the Scribe. Only before you leave the starting area; after that they're locked for the run. You can still invest cells in a level that is off.

Changing one restarts Prisoners' Quarters with new loot, like changing Boss Cells does.

If you disable this mod while a level is off, it stays off until you re-enable the mod.

**Needs** Better Scribe Menu (#126)

</details>

<details><summary><b>Hold Activate to Sell on Item Altars</b> (#26)</summary>

**Before**

On "pick one, the others vanish" altars, you have to pick an item up, drop it, and then hold Activate to sell it.

**With the mod**

Hold Activate directly on the altar to sell the item right away, just like regular drops.

</details>

<details><summary><b>Shops &amp; Altars Always Show the Swap Screen</b> (#82)</summary>

**Before**

Buying gear at a shop or picking from a "take only 1" altar automatically fills an empty slot without asking, only opening the swap screen when both slots are full.

**With the mod**

Always opens the swap screen at shops and altars so you don't accidentally buy or pick up an item you didn't want.

</details>

<details><summary><b>Unlimited Shop Restocks (Cap Raised to 60)</b> (#132)</summary>

**Before**

Shops can only be restocked twice.

**With the mod**

Raises the restock limit to 60 at the same gold cost per restock.

</details>

<details><summary><b>Hold Activate Early to Recycle</b> (#209)</summary>

**Before**

Pre-holding Activate before an item lands only recycles it faster with strict timing; holding too early stalls the bar at full, and holds started inside menus are ignored.

**With the mod**

Tracks the Activate hold from the moment it's pressed (including inside menus). Once you're in range, the item recycles immediately if you've held long enough (capped at one item per press).

</details>

<details><summary><b>Ramparts Guarantees Missing Blueprint Endings</b> (#83)</summary>

**Before**

The Ramparts drop-down dead end only spawns \~70% of the time and splits evenly between Nerves of Steel, Stun Grenade, and an empty room (\~23% each).

**With the mod**

Guarantees the Nerves of Steel room if you don't have it yet, then the Stun Grenade room once you do ("have" = unlocked or currently carried). Once you have both, it's random like vanilla.

</details>

<details><summary><b>Auto Blueprint Turn-In on Passage Entry</b> (#124)</summary>

**Before**

Blueprints are only handed in when you talk to the Collector.

**With the mod**

Carried blueprints are turned in automatically as soon as you enter the Collector's passage.

**Needs** Hide Twitch Mode From Title Menu (#143)

</details>

<details><summary><b>Better Clock Tower Bells (Louder, Either Order, Bell-Ringer's Key)</b> (#73)</summary>

**Before**

Clock Tower secret bells are quiet enough to be drowned out by music, only accept one fixed order, and drop a "Bell Tower Key".

**With the mod**

Bells play at your loudest volume slider with screen shake on hit, can be rung in either forward or reverse order, and drop a renamed "Bell-Ringer's Key".

</details>

<details><summary><b>Prisoners' Quarters Secret Walls Look Passable</b> (#77)</summary>

**Before**

Some walk-through walls in Prisoners' Quarters (including the Disengagement blueprint secret) look completely solid instead of using the crumbly, holey passable wall texture.

**With the mod**

Every walk-through wall in Prisoners' Quarters uses the crumbly passable look. Other biomes are unchanged.

</details>

<details><summary><b>Teleporter Line Always Shown on Map</b> (#155)</summary>

**Before**

On the full-screen map, the line connecting you to the selected teleporter disappears when you zoom out.

**With the mod**

The teleporter line stays visible at every zoom level on the full-screen map. Room icons and labels still hide when zoomed out.

</details>

<details><summary><b>Cells From Tubes Always Reach You</b> (#177)</summary>

**Before**

Breaking a glass cell tube and walking away freezes the tube and its cells as soon as they go off-screen.

**With the mod**

Cells from broken glass tubes fly to you from any distance so you can keep moving.

</details>

<details><summary><b>Lanterns on the Map</b> (#204)</summary>

**Before**

Forgotten Sepulcher's lanterns aren't shown on the map.

**With the mod**

Marks lanterns in explored areas with a dedicated map icon, which disappears once a lantern burns out.

</details>

<details><summary><b>Starting Items Don't Repeat From Last Run</b> (#41)</summary>

**Before**

The starting bow, melee weapon, and shield roll purely at random, so restarting can hand you the exact same gear again.

**With the mod**

Each starting slot avoids the item it rolled on the previous run, making pause-menu restarts reroll more reliably.

</details>

<details><summary><b>Better Scribe Menu</b> (#126)</summary>

**Before**

The Scribe only lists items you've already unlocked.

The Scribe's lists scroll slowly, making it tedious to reach the bottom.

The Scribe's Progress screen can only be opened by talking to the Scribe in Prisoners' Quarters.

**With the mod**

Lists missing items at the bottom as dark ??? rows. Location hints show up once you've visited the biome, and "Dropped by" hints once you've killed that enemy. Shows missing runes once obtainable, how to get your next Boss Cell (once you own one), displays completion counts (e.g., 46/57), and adds Mutations and Locked Blueprints tabs.

Scrolls 2.4x faster, and Left/Right jump to the previous/next section.

Adds a Progress button to the Pause menu so you can check it anytime during a run.

Shows your Legendary Forge levels under Upgrades. With "Turn Legendary Forge +/++/S Off for a Run" on, you can turn them on or off there at the start of a run.

The Biomes page is now a map of the run. It shows where each biome leads, how often you visited it and the route of your current run. Exits you never took show as ???. Press Activate (R) on the map screen to see it there, and again to go back.

The Monsters page shows the blueprints each enemy can still drop for you, and lists those enemies first.

**Needs** Hide Twitch Mode From Title Menu (#143)

</details>

<details><summary><b>Menus Follow Every Directional Press</b> (#141)</summary>

**Before**

Pressing a direction again within 0.2s of the last move is ignored in menus.

**With the mod**

Every press moves the cursor immediately so mashing works. Holding a direction still repeats like before.

</details>

<details><summary><b>Hide Twitch Mode From Title Menu</b> (#143)</summary>

**Before**

The Play submenu on the title screen shows a Twitch / streaming mode entry.

**With the mod**

Hides that entry, as a lot of these mods hide in the twitch code. (The game would instantly crash if you forced into twitch mode.)

</details>

<details><summary><b>Auto Pause</b> (#187)</summary>

**Before**

The game keeps running when you switch to another window.

**With the mod**

Automatically opens the pause menu when the game loses focus (whenever manual pausing is allowed). Can be toggled off under Options > Gameplay.

</details>

<details><summary><b>Playtime on the Save Screen</b> (#196)</summary>

**Before**

The save select screen doesn't display playtime.

**With the mod**

Displays total playtime on each save slot (paused time excluded).

Because the game didn't track playtime before, counting starts once this mod is enabled.

</details>

<details><summary><b>Better Mouse in Menus</b> (#205)</summary>

**Before**

The scroll menu ignores mouse input, hovering over Legendary Forge upgrades doesn't select them, and the Minor Forge snaps focus back to the cursor when navigating with the keyboard.

**With the mod**

Enables mouse selection on the scroll menu and hover selection in the Legendary Forge, and only updates menu focus when the mouse actually moves. Can be disabled for all menus under Options > Gameplay.

</details>

<details><summary><b>Unlimited Save Slots</b> (#225)</summary>

**Before**

The save select screen always has 7 slots.

**With the mod**

Shows all your saves plus one empty slot. Using the empty slot adds a new one.

A deleted save leaves its slot empty. With this mod off, saves past slot 7 are hidden, not deleted.

</details>

<details><summary><b>Rename Saves</b> (#226)</summary>

**Before**

Saves only have a number.

**With the mod**

Press Activate (R) on the save select screen to give a save a name. It shows next to the slot number, and a copied save keeps it.

Typing needs a keyboard.

</details>

<a id="qolbal"></a>

## QoL + Balance

Convenience that also changes balance, even slightly.

<details><summary><b>Invisible Iframes While Mantling (DoT Ignores Invisible Iframes)</b> (#53)</summary>

**Before**

Mantling a ledge, hopping onto a low ledge, or climbing off the top of a ladder leaves you vulnerable for 0.25-0.55s.

Invisible iframes (used only on pit respawns in Ramparts in vanilla) blocks all damage, including DoT.

**With the mod**

You gain invisible iframes while mantling, hopping onto a low ledge, or climbing off the top of a ladder (platform snap-ups and dropping down ladders are unchanged).

Invisible iframes no longer block DoT ticks.

</details>

<details><summary><b>Interacting Doesn't Cancel Rolls</b> (#85)</summary>

**Before**

Pressing Activate (R) mid-roll to pick up items, open doors, or use altars cancels the roll.

**With the mod**

Interacting during a roll no longer cancels it.

</details>

<details><summary><b>Missing Roll Input Buffers</b> (#102)</summary>

**Before**

Pressing roll right after throwing your Homunculus head is ignored instead of queued.

Roll inputs queue for 0.3s during most action locks, except stuns where they get dropped.

**With the mod**

A roll pressed during the throw is queued for 0.3s and fires as soon as you can move.

Roll inputs now queue for 0.3s during stuns too, firing as soon as the stun ends.

</details>

<details><summary><b>Roll Cancels Flask Wind-Up</b> (#147)</summary>

**Before**

Pressing Roll while starting to drink the health flask either fails (vanilla) or rolls while the drink finishes anyway (with Mod #2), healing and spending a charge.

**With the mod**

Pressing Roll or Shield during the flask wind-up cancels it. You are locked in with no roll once the drinking animation starts.

**Needs** Homunculus Feel (#84)

</details>

<details><summary><b>Homunculus Feel</b> (#84)</summary>

**Before**

Pressing the Homunculus key always locks your body to steer the head, freezes you briefly on throw and landing, and cancels if you attack or roll.

The thrown Homunculus head only checks for enemies to bite every 0.1s, letting it fly right past them.

**With the mod**

Tap to throw your head while keeping full body control (it returns on landing or after 0.8s unless it latches onto an enemy). You can't throw it during a roll. Hold (\~0.5s) to steer like vanilla with no freeze frames. Rolling or using a shield while steering calls the head back instantly, gives you control again, and still goes through. You can't attack while steering, but you can pause. A thrown head sticks to the wall it hits, even without holding a direction.

Checks for enemies on every physics frame (30 times a second) from the moment it leaves your body.

**Needs** Hide Twitch Mode From Title Menu (#143)

</details>

<details><summary><b>Melee &amp; Bow Recovery Cancel (Roll / Shield)</b> (#2)</summary>

**Before**

Roll and shield inputs are ignored until a melee swing or bow shot finishes its recovery.

**With the mod**

You can cancel melee and bow recovery at any point with a roll or shield parry. Interrupting a roll with an attack also lets you buffer another roll.

</details>

<details><summary><b>Instant Arrow Return</b> (#116)</summary>

**Before**

Returning arrows don't refill ammo until they finish flying back to you, and arrows knocked out of enemies sit on the floor for up to \~1.3s and only return when you're nearby.

Arrows stay stuck in bosses during invincible phases (Hand of the King's jump, Conjunctivius hiding or summoning tentacles).

**With the mod**

Arrows count as ammo the instant they start returning (the flight is visual only), and arrows dislodged by death, parry, or anything else return immediately from any distance.

Arrows stuck in a boss are refunded immediately when it goes invincible and fly back visually.

**Needs** Hide Twitch Mode From Title Menu (#143)

</details>

<details><summary><b>Long Forcefields Fade Early</b> (#60)</summary>

**Before**

Forcefields (Emergency Triage, Disengagement, Rampart parry, etc.) stay visible until the last frame of invulnerability, giving no warning before they drop.

**With the mod**

Any forcefield lasting 2s or longer visually fades out 0.7s before it ends while keeping you invulnerable for the full duration.

</details>

<details><summary><b>Shield Tap Input Buffer</b> (#111)</summary>

**Before**

Tapping your shield while locked in attack recovery, an Assault Shield dash, or a stun does nothing.

**With the mod**

Shield taps buffer for 0.3s and fire as soon as you're able to act, including coming out of stuns (like hitting a Shieldbearer) or chaining Assault Shield dashes.

**Needs** Homunculus Feel (#84)

</details>

<details><summary><b>Parry During Invisible Iframes</b> (#211)</summary>

**Before**

During invisible iframes (such as after an OSP stun), attacks pass straight through you and can't be parried.

**With the mod**

Shields now parry normally during invisible iframes, while unparried attacks still deal no damage.

</details>

<details><summary><b>OSP Invisible Iframes (Stun + 0.8s) &amp; Multi-Hit Trigger</b> (#14)</summary>

**Before**

One-Shot Protection gives no iframes, so you can die while still stunned, and multi-hit attacks can bypass it entirely.

**With the mod**

Triggering OSP clears burn, bleed, and poison, and gives invisible iframes for your stun duration plus 0.8s. Multi-hits landing inside the Rally merge window can no longer bypass OSP.

</details>

<details><summary><b>Disengagement &amp; YOLO Forcefield Status Immunity</b> (#30)</summary>

**Before**

Disengagement and YOLO forcefields block direct hits, but status effects still tick through them.

**With the mod**

While a Disengagement or YOLO revive forcefield is active, you can't gain harmful status effects. Both also clear existing status effects on activation (YOLO keeps its brief revive stun).

**Needs** Disengagement 25-Kill Recharge &amp; Overhead Counter (#13)

</details>

<details><summary><b>YOLO Revival Protection (+2 HP, OSP &amp; Disengagement Reset)</b> (#5)</summary>

**Before**

YOLO revives you at 25% max HP rounded down (putting you below the OSP threshold 75% of the time), leaves the 45s OSP cooldown running, and puts Disengagement on a 300s cooldown.

**With the mod**

Adds +2 HP on revive so you always land strictly above 25% HP, readies OSP immediately, and clears Disengagement's cooldown.

</details>

<details><summary><b>Spikes Cancel the Landing Stun</b> (#197)</summary>

**Before**

Falling into a spike pit can leave you in landing stun long enough to take a second hit from the same spikes.

**With the mod**

Taking a spike hit immediately cancels hard-landing stun.

</details>

<details><summary><b>Prisoners' Quarters Exit Timed Doors (3:00 Minutes)</b> (#1)</summary>

**Before**

The timed doors right outside Prisoners' Quarters lock at 2:00.

**With the mod**

They now lock at 3:00.

</details>

<details><summary><b>Cells and Gold Fly Through Walls</b> (#178)</summary>

**Before**

Cells, Greed Shield gold, and gold from the "Get gold as well as a cell" affix only fly to you with a clear line of sight.

**With the mod**

They now fly through walls and floors like regular gold, at the same pickup range.

</details>

<details><summary><b>Cells Don't Stay Behind</b> (#190)</summary>

**Before**

Cells mid-flight freeze when you go through a door and are lost when you exit a biome.

**With the mod**

Any cells already flying toward you are collected automatically the moment you leave.

</details>

<a id="tweaks"></a>

## Gameplay Tweaks

Small balance changes: numbers, costs, one rule. The game plays the same.

<details><summary><b>Shorter Wall Jump Cooldown (0.5s)</b> (#142)</summary>

**Before**

After jumping off a wall, you wait 0.7s before you can cling to that same wall again.

**With the mod**

Wait 0.5s instead of 0.7s. The 0.65s drop-off / timeout lock and all other wall timers stay the same.

</details>

<details><summary><b>Double Jump Refreshes Wall Cling</b> (#198)</summary>

**Before**

Jumping or dropping off a wall puts a brief re-cling cooldown on that side, even if you double jump.

**With the mod**

Double jumping resets the wall-cling cooldown immediately.

</details>

<details><summary><b>Slam Through Ram Rune Floors</b> (#218)</summary>

**Before**

Downward smashing a Ram Rune floor stops your momentum on impact, pausing briefly before you fall through.

**With the mod**

Breaks through the floor without stopping, keeping full downward-smash momentum until you hit solid ground.

</details>

<details><summary><b>Homunculus Bite Roots Without Damaging</b> (#103)</summary>

**Before**

The Homunculus head bites for 17.5 base damage every 0.5s (flinching the enemy) while rooting for 3.5s, and stays attached until the enemy dies or you recall it.

**With the mod**

The bite deals no damage, roots the enemy for 3.5s, and automatically detaches when the root ends.

</details>

<details><summary><b>Homunculus Throw Travels Farther</b> (#120)</summary>

**Before**

The Homunculus head is thrown at normal velocity.

**With the mod**

Throws the Homunculus head about 30% harder.

</details>

<details><summary><b>Nutcracker Crits on Stunned Targets</b> (#29)</summary>

**Before**

Nutcracker has 98 base DPS, never crits, and stuns targets above 75% health for 1.1s.

**With the mod**

Nutcracker has 134 base DPS and 297 crit DPS. It crits if the target is stunned, frozen or rooted, but no longer stuns by itself.

</details>

<details><summary><b>Downward Smash Burn Works From Any Height</b> (#44)</summary>

**Before**

The "Downward smash attacks burn the ground" affix only triggers from a big drop, unlike the identical-looking inflammable oil affix which works from any height.

**With the mod**

Downward smash burn now triggers from any height, matching the oil affix.

</details>

<details><summary><b>Valmont's Whip Faster Swing &amp; Bigger Tip</b> (#80)</summary>

**Before**

Valmont's Whip swings every 0.75s for 40 base damage (\~53 DPS) or 240 on a tip crit (\~320 DPS), with a 9 px crit zone at the tip (or half a big enemy's body radius).

**With the mod**

Makes the entire swing (wind-up, animation, recovery) 30% faster and widens the tip crit zone by 50%. Damage is rebalanced to 115 base DPS and 204 crit DPS.

</details>

<details><summary><b>Spartan Sandals Faster Kicks &amp; Wall Slams</b> (#81)</summary>

**Before**

Spartan Sandals kick slowly (40 damage every 0.75s, 53 DPS) with a low 1-tile hitbox. Knockback decays after 5 kicks on the same enemy and is only 25% on elites. Kicks interrupt wind-ups, wall slams deal bonus damage plus a 1s stun, and only the kick itself heals Rally.

**With the mod**

Halves the cooldown, doubles knockback with no decay (50% on elites), and sets DPS to 140 base / 170 wall slam (shown as a crit). Hitbox is now 2.7 tiles and centered like the Rusty Sword. Wall slams and fall damage heal Rally, and kicks only stun on wall hits.

**Needs** Mutation Bonus Damage Heals Rally (#70)

</details>

<details><summary><b>Rapier Post-Roll Crit Window Extended (0.4s to 0.45s)</b> (#99)</summary>

**Before**

Rapier crits for 0.4s after a roll, which is usually just shy of covering the second swing.

**With the mod**

Extends the crit window to 0.45s so the first two swings after a roll both crit.

</details>

<details><summary><b>Starting Rusty Sword, Bow &amp; Shield Get Forge Upgrades</b> (#101)</summary>

**Before**

The Rusty Sword, Beginner's Bow, and Old Wooden Shield never receive + / ++ / S Forge upgrades at any Boss Cell level.

**With the mod**

They now get Forge upgrades like random starting gear, capped by Boss Cell level the same way.

</details>

<details><summary><b>Swift Sword 25% Faster</b> (#105)</summary>

**Before**

Swift Sword's 3-hit combo takes 1.2s and hits for 35 / 40 / 60 (112.5 DPS).

**With the mod**

Every swing is 25% faster (wind-up, animation, and recovery) and hits for 30 / 35 / 52 (122 DPS).

</details>

<details><summary><b>Fire Grenade Loses Passive Damage Reduction</b> (#38)</summary>

**Before**

Fire Grenade gives passive Damage Reduction while equipped.

**With the mod**

Fire Grenade no longer gives passive DR and gets standard item-level damage scaling instead (like Powerful Grenade).

</details>

<details><summary><b>Fire Grenade Burn Affix Fixes</b> (#93)</summary>

**Before**

The "+100% damage dealt, +100% damage taken" affix on Fire Grenade only doubles impact damage and ignores the burn DPS.

"Speed after a kill" on Fire Grenade only triggers if the grenade's impact hit the enemy within the last 5s, missing later burn kills and enemies that walk into the fire.

**With the mod**

The affix now multiplies burn DPS as well (x3 with two copies). Damage taken is unchanged.

Any burn kill now triggers the speed boost while your Fire Grenade has the affix. Impact-hit kills still work like vanilla.

**Needs** Hide Twitch Mode From Title Menu (#143)

</details>

<details><summary><b>Cluster Grenade Nerf</b> (#128)</summary>

**Before**

Cluster Grenade drops 6 bombs of 42 damage each (252 total) on a 16s cooldown.

**With the mod**

Lowers each bomb to 30 damage (180 total) on the same 16s cooldown.

Other grenades' base damage for comparison.

- Infantry 55 (5.8s CD), Powerful 70 (15s), Magnetic 66 over 5.5s (16s), Fire 12 + 25/s burn (16s), Oil 40 (8s), Ice 35 (18s), Stun 20 (18s).

</details>

<details><summary><b>Hunter's Grenade Recharges Each Biome</b> (#139)</summary>

**Before**

Throwing Hunter's Grenade turns it into a Blueprint Extractor and permanently uses it up.

**With the mod**

After extracting or killing the elite, you get a greyed-out used Hunter's Grenade back, which recharges when you enter the next biome.

IF YOU TURN THIS OFF
Your run stays. A used Hunter's Grenade becomes a normal one you can throw right away.

IF YOU RESTORE THE ORIGINAL GAME
Same, but a run with a used grenade continues from the start of the biome.

**Needs** Hide Twitch Mode From Title Menu (#143)

</details>

<details><summary><b>Tonic &amp; Vampirism Buff and Dual-Scaling</b> (#117)</summary>

**Before**

Tonic heals 30 base HP and Vampirism heals 4 base HP per hit. Vampirism only scales with Tactics despite being Tactics/Survival.

**With the mod**

Tonic heals 70 base HP and Vampirism heals 8 base HP per hit, with both scaling off Tactics or Survival (whichever is higher) using base \* 1.15^(scrolls - 1).

Average healing per use as a share of max HP (without health mutations; Vampirism lasts 10s).

- Tactics runs get \~35% from Tonic and \~80% from Vampirism (\~4% per hit over 20 hits).
- Survival runs get \~15% from Tonic and \~35% from Vampirism (\~2% per hit over 20 hits, same flat heal against a larger HP pool).

</details>

<details><summary><b>Corrupted Power Scales With Item Level</b> (#129)</summary>

**Before**

Corrupted Power has 50 base DPS and gets passive DR instead of damage scaling from item levels, causing it to fall off late-game.

**With the mod**

Raises base DPS to 100, removes its passive DR, and gives it standard item-level damage scaling (its on-use arrows, fire, and poison scale too). For example, a VII-L at 13 Brutality jumps from \~268 DPS to \~1600 DPS.

</details>

<details><summary><b>Phaser Targets Minions Last</b> (#136)</summary>

**Before**

Phaser can teleport you behind a minion (corpse flies, worms, elite helpers, spawnlings) instead of a real enemy.

**With the mod**

Phaser only targets minions when no real enemy is in range.

</details>

<details><summary><b>Depleted Items Recharge in Next Biome</b> (#153)</summary>

**Before**

Items that recharge in the next biome (Tonic, Vampirism, and Hunter's Grenade with Mod #139) recharge as soon as you enter the passage between biomes.

**With the mod**

Those items stay empty in the passage and recharge when you actually enter the next biome or boss arena.

</details>

<details><summary><b>Swarm Removed</b> (#183)</summary>

**Before**

The Swarm grenade spawns in normal item pools, and Disgusting Worms drop its blueprint.

**With the mod**

Removes Swarm from item pools, and Disgusting Worms no longer drop its blueprint. Any Swarm already in your inventory stays.

</details>

<details><summary><b>Shield Dual-Scaling (Parry Shield Brut/Tac &amp; Assault Shield Brut/Surv)</b> (#9)</summary>

**Before**

Parry Shield and Assault Shield are both Survival-only.

**With the mod**

Parry Shield is now Brutality/Tactics, and Assault Shield is now Brutality/Survival.

</details>

<details><summary><b>Greed Shield Gets Damage Reduction</b> (#18)</summary>

**Before**

Greed Shield doesn't get passive Damage Reduction.

**With the mod**

Greed Shield now gets passive Damage Reduction like other DR shields.

</details>

<details><summary><b>Rampart Loses Passive Damage Reduction</b> (#32)</summary>

**Before**

Rampart gives passive Damage Reduction while equipped.

**With the mod**

Rampart no longer gives passive DR and gets standard item-level damage scaling instead (like Punishment and Spiked Shield). Its 85% block and 3s parry forcefield are unchanged.

</details>

<details><summary><b>Parries &amp; Downward Smashes Refresh Roll Cooldown</b> (#68)</summary>

**Before**

You have to wait out your roll cooldown even if you parry an attack or start a downward smash in between.

**With the mod**

Any successful parry or downward smash instantly refreshes your roll cooldown.

</details>

<details><summary><b>Minimum 1.5s Parry Stun on Every Shield</b> (#69)</summary>

**Before**

Parry stun varies by shield (Punishment 0s, Assault 0.4s, Parry 0.7s, Old Wooden 0.8s, Bloodsucking 0.9s, Spiked/Rampart/Greed 1.5s, Thunder/Cudgel 2.5s).

**With the mod**

Raises every shield below 1.5s up to a 1.5s parry stun (Old Wooden, Bloodsucking, Parry, Assault, and Punishment). Shields at 1.5s or longer are unchanged, and Frontline (Mod #8) has its own 1.5s stun.

</details>

<details><summary><b>Caster Orb Reflect Speed x2</b> (#145)</summary>

**Before**

After reflecting a Caster's orb, it travels back at 0.5 tiles/tick. An unreflected caster's orb travels at 1.25 tiles/tick.

**With the mod**

Reflected orbs travel back twice as fast, for a total of 1 tile/tick.

</details>

<details><summary><b>Parry Shield Duplicates Caster Orbs</b> (#146)</summary>

**Before**

Parrying a Caster orb with the Parry Shield reflects only 1 orb (unlike normal projectiles, which split into 5).

**With the mod**

Parrying a Caster orb with the Parry Shield spawns 4 extra blue reflected orbs matching the Parry Shield spread, just like other projectiles (each bonus orb deals 1/4 damage, for 2x total damage).

</details>

<details><summary><b>Bigger Parried Inquisitor Bolts</b> (#184)</summary>

**Before**

Parried Inquisitor bolts use the same tiny hitbox as other parried projectiles, making them easy to miss.

**With the mod**

Doubles the hitbox of parried Inquisitor bolts (including Parry Shield's extra projectiles). Visuals are unchanged.

**Needs** Parried Inquisitor Bolts Go Through Walls (#151)

</details>

<details><summary><b>Dash During Assault Shield Dash</b> (#217)</summary>

**Before**

You have to wait for an Assault Shield dash to finish before you can start another one.

**With the mod**

Lets you start a new dash mid-dash once the cooldown is up, matching how regular shields can chain parries.

</details>

<details><summary><b>Assault Shield Dashes Through Doors</b> (#222)</summary>

**Before**

Breaking a door with an Assault Shield dash pushes you back and cuts your speed by more than half.

**With the mod**

Smashes straight through doors at full speed. Hitting enemies still slows the dash as usual.

</details>

<details><summary><b>Trap Armor Amulet Affix (Replaces Invisibility)</b> (#40)</summary>

**Before**

Amulets can roll the starred Invisibility affix (turn invisible after 5s without attacking, first attack deals +150% damage).

**With the mod**

Replaces Invisibility with Trap Armor (-40% damage from spikes, spiked balls, saws, and arrow traps). It rolls as a normal, non-starred affix with weight 25.

Amulets that already have Invisibility convert to Trap Armor.

**Needs** Hide Twitch Mode From Title Menu (#143)

</details>

<details><summary><b>Affix Pool Rebalance</b> (#86)</summary>

**Before**

Several weak or gimmicky affixes roll frequently while useful ones like bleed and crit speed barely appear (weight 1).

Every affix shares one roll weight across all item types, so changing grenade weights also changes weapon weights.

Shields can roll "shoots an arrow forward", "shoots an arrow upward", and "launches a grenade". Spartan Sandals can roll "faster movement after a critical hit" and "critical hits deal more damage".

**With the mod**

Adjusts affix roll weights on new drops (existing gear is unchanged).

REMOVED (WEIGHT SET TO 0)
- "Victims release worms" (was 30)
- "Heals 35% HP when used" (was 1)
- "Poison heals you instead of hurting you" (was 10)
- "Immune to poison" (was 40)
- "Damage you take is also dealt to the enemy" (was 100)
- "+75% damage to a slowed target" (was 10)

LOWERED
- "Less damage taken from projectiles" (100 to 25)
- "More damage while at full health" (60 to 20)
- "Heal on melee hits, but take more damage" (100 to 20)

RAISED
- "Causes bleeding" (1 to 10)
- "Much more damage dealt and taken" (1 to 5)
- "Faster movement after a critical hit" (1 to 5)

Lets grenades, turrets, and skills use their own affix roll weights separately from weapons and amulets. Currently sets "+100% damage dealt and taken" to weight 10 on weapons and 5 on grenades/skills (new drops only).

Bans those affixes from rolling on shields and Spartan Sandals on new drops (existing items keep their affixes).

**Needs** Hide Twitch Mode From Title Menu (#143)

</details>

<details><summary><b>+Damage Affixes Boost Damage over Time</b> (#97)</summary>

**Before**

Situational +damage affixes (like +100% to burning enemies) only boost direct hits and ignore bleed, poison, and burn applied by that item.

**With the mod**

+damage affixes now boost DoT too, and the item's description shows the boosted numbers. +100% / +300% damage works on every DoT, including turrets, traps, grenades, shields, clouds and burning ground. Affixes that need a burning, rooted etc. target are checked each time DoT is applied. DoT that is already on an enemy keeps its damage.

**Needs** Disengagement &amp; YOLO Forcefield Status Immunity (#30), Fire Grenade Burn Affix Fixes (#93), Item Card Counts +100% Damage (#130)

</details>

<details><summary><b>Amulet Projectile Resist Lowered to 40%</b> (#107)</summary>

**Before**

The "Damage from projectiles reduced" amulet affix gives -75%.

**With the mod**

Lowers it to -40%.

</details>

<details><summary><b>Cursed-Chest Items (+40% Damage Dealt &amp; Taken)</b> (#108)</summary>

**Before**

Cursed-chest items list +20% damage taken, which the game never actually applies.

**With the mod**

Each cursed-chest item deals +40% damage (including DoT), added to its other +X% damage affixes, and multiplies all damage you take by 1.4x. Items without a +X% damage line of their own (Cudgel, Ice Bow, Tonic...) only get the damage taken.

**Needs** Hide Twitch Mode From Title Menu (#143)

</details>

<details><summary><b>Half Damage Taken Penalty on Skills &amp; Shields</b> (#121)</summary>

**Before**

Skills, grenades, traps, and shields with "+damage dealt, +damage taken" affixes carry the same damage-taken penalty as main weapons, and shields can't roll the +100% affix.

**With the mod**

Halves the damage-taken penalty on skills, shields, Ice Bow, and Hokuto's Bow (+100% dealt / +50% taken; cursed-chest +40% / +20%). Non-DR shields can now roll +100% dealt / +50% taken.

**Needs** Cursed-Chest Items (+40% Damage Dealt &amp; Taken) (#108)

</details>

<details><summary><b>Rebalanced Status Damage Affixes</b> (#122)</summary>

**Before**

+100% to burning, +50% to poisoned (weapon affix), +30% to bleeding, and +25% to stunned targets (weapons only).

**With the mod**

+80% to burning, +70% to poisoned (weapon affix), +60% to bleeding, and +40% to stunned targets (now also rolls on skills).

</details>

<details><summary><b>New Affix (+40% Damage to Rooted Targets)</b> (#123)</summary>

**Before**

No affix boosts damage against rooted enemies.

**With the mod**

Weapons and skills can roll +40% damage to rooted targets (excluded from shields, Wolf Trap, and Root Grenade).

**Needs** Legendary Stars Rework (Up to 2 Stars, Duplicates Stack) (#87)

</details>

<details><summary><b>Item DR Ignores Boss Cell Item Levels</b> (#47)</summary>

**Before**

Shield, amulet, and skill DR increases with item level (5% per level on gear, 10% on amulets). Higher Boss Cells bump item levels (+2 at 3 BC, +4 at 4 BC), giving much higher DR than on 0 BC.

**With the mod**

Item DR is always calculated using its 0 BC item level (tooltips reflect the new value). All other stats are unchanged.

</details>

<details><summary><b>Gold Cell Pickup Range</b> (#179)</summary>

**Before**

Gold from the "Get gold as well as a cell" affix and Greed Shield only pulls in from 3 tiles away, compared to 7 tiles for cells and regular gold.

**With the mod**

Increases its pickup range to 7 tiles to match cells.

</details>

<details><summary><b>Kill Speed Lasts Longer While the Timer Is Paused</b> (#201)</summary>

**Before**

The kill-streak speed buff drains at normal speed even while the run timer is paused.

**With the mod**

Drains at half speed wherever the run timer is paused (shops, passages, treasure rooms, etc.).

</details>

<details><summary><b>Tainted Flask Lasts 3x Longer</b> (#62)</summary>

**Before**

Tainted Flask's DPS buff lasts 12s after drinking a health flask.

**With the mod**

Extends the buff to 36s and updates the description.

</details>

<details><summary><b>Necromancy Heals Twice as Much</b> (#90)</summary>

**Before**

Necromancy heals 2 HP per kill (scaled by tier).

**With the mod**

Necromancy heals 4 HP per kill (scaled the same way), with an updated tooltip.

</details>

<details><summary><b>Emergency Triage Keeps Full Flask Heal</b> (#91)</summary>

**Before**

Emergency Triage adds a 3s forcefield after drinking a flask, but cuts flask healing from 60% to 45% max HP.

**With the mod**

Keeps the 3s forcefield while restoring full 60% flask healing, and removes the heal penalty line from the description.

</details>

<details><summary><b>Dead Inside Gives +35% HP</b> (#119)</summary>

**Before**

Dead Inside grants +30% max HP.

**With the mod**

Dead Inside grants +35% max HP.

</details>

<details><summary><b>Mutations Keep Up on Boss Cells</b> (#199)</summary>

**Before**

Higher Boss Cells raise dropped gear levels (increasing weapon damage), while damage mutations don't scale with them.

**With the mod**

Damage mutations now receive the same Boss Cell scaling bonus as gear dropped in the current biome, keeping pace with weapons like on 0 BC.

</details>

<details><summary><b>YOLO Malaise Reduction (5 Pips)</b> (#7)</summary>

**Before**

A YOLO revive clears all 10 Malaise pips down to 0.

**With the mod**

A YOLO revive removes 5 Malaise pips instead (down to a minimum of 0).

</details>

<details><summary><b>YOLO Revive Forcefield Lasts 6s</b> (#72)</summary>

**Before**

A YOLO revive gives a 3s forcefield (compared to Disengagement's 6s).

**With the mod**

Extends the YOLO revive forcefield to 6s.

</details>

<details><summary><b>Shield Hit-Iframes Don't Cut Rally Healing</b> (#43)</summary>

**Before**

Taking a hit while holding a shield gives 0.5s of invincibility, which cuts your Rally healing per hit by 65%.

**With the mod**

Neither a shield's built-in 0.5s hit-iframes nor the 0.5s "shield when used" affix reduce Rally healing anymore. Longer forcefields like Disengagement still do.

</details>

<details><summary><b>Grenades Heal Rally (Including Affix &amp; Parried Grenades)</b> (#45)</summary>

**Before**

Only direct weapon/skill hits heal your Rally bar; grenades (including parried enemy grenades), turrets, and DoT don't.

**With the mod**

Grenade explosions now heal Rally like direct hits, including affix-spawned grenades and enemy grenades you parry or knock back.

</details>

<details><summary><b>Rally Heal Soft Cap (35% Past 20% Max HP) &amp; Grouped Multi-Hits</b> (#46)</summary>

**Before**

Hits heal 12% of their damage as Rally, hard-capped at 20% max HP per hit with anything above lost.

**With the mod**

The 20% max HP cap is now a soft cap. Healing up to 20% max HP goes through in full, and 35% of anything past that goes through.

Swings that hit multiple enemies at once (plus any mutation bonus hits landing in the same instant) are summed first and capped once as a single hit.

</details>

<details><summary><b>Longer Rally Merge Window (0.8s)</b> (#48)</summary>

**Before**

Taking another hit only extends your current Rally bar if it lands within 0.6s; later hits start a fresh bar and wipe out the old one.

**With the mod**

Extends the merge window to 0.8s so enemy multi-hits more consistently extend the same Rally bar.

</details>

<details><summary><b>Mutation Bonus Damage Heals Rally</b> (#70)</summary>

**Before**

Bonus damage from +DPS mutations (like Vengeance or Combo) doesn't heal Rally.

**With the mod**

Mutation bonus damage now heals Rally whenever the weapon triggering it heals Rally.

**Needs** Grenades Heal Rally (Including Affix &amp; Parried Grenades) (#45), Mutations Deal Their Listed DPS (#57)

</details>

<details><summary><b>Death Orb Doesn't Heal Rally</b> (#156)</summary>

**Before**

The Death Orb heals your Rally bar just by passing through enemies.

**With the mod**

The Death Orb never heals Rally.

</details>

<details><summary><b>Normalized 1-2 BC Healing Fountains</b> (#125)</summary>

**Before**

At 1 BC, the healing fountain after Conjunctivius leading to Slumbering Sanctuary is broken, unlike the Graveyard and Black Bridge passages.

At 1 BC, the passage into Forgotten Sepulcher keeps a working healing fountain, giving that route 5 fountains while Clock Tower and Cavern routes get 4.

At 2 BC, only the passages after the first boss and before Time Keeper have a single Flask Recharge.

**With the mod**

Fixes the 1 BC fountain in the passage to Slumbering Sanctuary to match the other routes (other difficulties unchanged).

Breaks the 1 BC fountain in the passage to Forgotten Sepulcher to match Clock Tower, giving every route 4 fountains.

Every passage with a fountain at 1 BC now has a single Flask Recharge at 2 BC, giving every route 4.

</details>

<details><summary><b>Malaise Gain Linked to Rally Bar</b> (#113)</summary>

**Before**

Enemy hits have a 0.2s Malaise lockout so a second hit within 0.2s doesn't add another pip.

**With the mod**

Only hits that start a new Rally bar add Malaise; follow-up hits that merge into your current Rally bar (within 0.8s with Mod #48) add none.

**Needs** Hide Twitch Mode From Title Menu (#143)

</details>

<details><summary><b>Malaise Food Chances (Non-Shop: 50% Small, 100% Large)</b> (#148)</summary>

**Before**

In 4 BC, all eligible food has a 75% chance to be infected (except the food shop's first extra slot, which is always clean).

**With the mod**

In 4 BC, outside of shops, small food has a 50% chance to be infected, while large food is always infected.

</details>

<details><summary><b>Half Boss Cell Damage Scaling on Level Traps</b> (#31)</summary>

**Before**

Each Boss Cell scales spike, spiked ball, saw, and arrow trap damage at the same rate as enemy damage.

**With the mod**

Each Boss Cell adds half as much trap damage as vanilla. 0 BC is unchanged, and only trap hits on you are affected.

</details>

<details><summary><b>Any Trap Hit Gives 2s Immunity to All Traps</b> (#96)</summary>

**Before**

Each trap type has its own separate post-hit immunity (spikes 2s, spiked balls 1s, saws and arrow traps none), so a different trap can hit you immediately.

**With the mod**

Getting hit by any level trap (spikes, spiked balls, saws, or arrow traps) grants 2s of immunity to all traps.

</details>

<details><summary><b>Toxic Water Poison Scales With Enemy Tier (Half BC Bonus)</b> (#100)</summary>

**Before**

Toxic water deals a flat 1 poison damage every 0.2s in every biome and on every Boss Cell.

**With the mod**

Toxic water scales with biome enemy tier and half the Boss Cell bonus (like traps), with doubled base damage, landing at roughly 90% of spike damage.

</details>

<details><summary><b>Oil &amp; Fire Work in Water (Oiled Enemies Only)</b> (#50)</summary>

**Before**

Oil doesn't spread in water, and fire fizzles immediately on anything standing in water, even oiled enemies.

**With the mod**

Oil grenades and oily ground now coat enemies in water, letting fire ignite oiled enemies there. Water itself still won't burn, un-oiled enemies stay fireproof, and oil + fire in water acts like regular fire (no oil spread explosion or oil bonus damage).

**Needs** Disengagement &amp; YOLO Forcefield Status Immunity (#30)

</details>

<details><summary><b>'!!' Warning on Unreactable Melee Attacks</b> (#88)</summary>

**Before**

Elites wind up attacks 2x faster (turning a Runner's 0.45s slash into 0.225s) while still showing the standard '!' warning.

**With the mod**

Melee attacks with less than 0.3s of wind-up display '!!' instead of '!'. Projectiles and bombs keep '!' since their travel time adds reaction time.

**Needs** Accurate '!' Attack Warning on Slowed Enemies (#27)

</details>

<details><summary><b>Elite Push Gives Invisible Iframes</b> (#89)</summary>

**Before**

When an elite aggros and pushes you away, you're stunned for 0.35s and can be hit during the stun.

**With the mod**

The elite push now gives invisible iframes for the stun plus 0.3s (0.65s total). The push and stun are unchanged.

**Needs** Hide Twitch Mode From Title Menu (#143)

</details>

<details><summary><b>Pirate Captain Cannonball Fuse Doubled</b> (#94)</summary>

**Before**

Pirate Captain's cannonballs explode 2s after being fired.

**With the mod**

Cannonballs explode after 4s. Damage and attack rate are unchanged.

</details>

<details><summary><b>Taking a Hit Ends Long Stuns</b> (#110)</summary>

**Before**

Getting hit while under a long stun (like a scream or stomp) leaves the long stun running.

**With the mod**

Any real hit ends the long stun and replaces it with normal short hit stun.

</details>

<details><summary><b>Golem Nerf (Slumbering Sanctuary)</b> (#28)</summary>

**Before**

Golem's punch has 25 base damage (same as an exploding Kamikaze bat) with a 0.4s charge and 1s cooldown, and its stomp stuns for 2s, letting it chain a stomp straight into a heavy punch.

**With the mod**

Punch base damage is lowered to 20 (same as a Slasher's finisher or Zombie's leap), with a 0.5s charge and 2s cooldown. Stomp stun is cut to 1s (stomp damage stays 15).

</details>

<details><summary><b>Golem Stops Pulling You After a Teleporter Escape</b> (#140)</summary>

**Before**

After you teleport away, a Golem keeps targeting you for 10s and can yank you back from anywhere in the biome.

**With the mod**

Using a teleporter interrupts any active Golem skill and drops its aggro on you.

**Needs** Hide Twitch Mode From Title Menu (#143)

</details>

<details><summary><b>Hand of the King Immune to Shield Freeze</b> (#133)</summary>

**Before**

Parrying Hand of the King with a freezing shield freezes him.

**With the mod**

Freezing shields no longer freeze Hand of the King. Parry stun still applies, and other enemies still freeze.

**Needs** Hide Twitch Mode From Title Menu (#143)

</details>

<details><summary><b>Conjunctivius Barrage Ready After Tentacles</b> (#189)</summary>

**Before**

After a tentacle wave ends, Conjunctivius's spike barrage starts on full cooldown (15s with Conjunctivius Rework, 20s without), delaying her first barrage.

**With the mod**

Her spike barrage is ready immediately when she returns from a tentacle wave. The cooldown between consecutive barrages is unchanged.

</details>

<details><summary><b>Masker Smoke Clears Faster</b> (#206)</summary>

**Before**

A Masker's smoke lingers for \~5s after it dies, and Maskers often spawn close enough for their smoke clouds to overlap.

**With the mod**

Smoke clears 3x faster after a Masker dies, and Maskers are spaced apart during generation so their smoke clouds don't overlap (where room layout allows).

</details>

<details><summary><b>Over-Limit Scrolls Raise Enemy HP or Damage, Not Both</b> (#66)</summary>

**Before**

Going past a biome's expected scroll count raises the enemy tier by 1 per extra scroll (roughly +13% enemy damage and +11% enemy HP at mid-game tiers), leaving an over-limit main-stat scroll worth only \~2% net damage at the cost of 11% effective HP.

Expected scroll caps at 0 BC (add +2 for 1 BC, +5 for 2 BC, +8 for 3 BC, +11 for 4 BC).

- Prisoners' Quarters (Biome 1) = 2
- Biome 2 = 4 (Prison Depths = 8)
- Biome 3 = 7-9
- Biome 4 (Bosses) = 12
- Biome 5 = 12-13
- Biome 6 = 14-17 (Cavern 14, Sepulcher 16, Clock Tower 17)
- Biome 7 (Bosses) = 17 (Giant) / 22 (Time Keeper)
- Biome 8 (High Peak Castle) = 23
- Biome 9 (Throne Room) = 27

**With the mod**

Over-limit scrolls no longer bump enemy tier. Instead, they split according to your build. Your main (highest) color's share gives enemies +9% HP per scroll, and your off-color share gives enemies +9% damage per scroll. You keep roughly 35% of every scroll, and off-color HP scrolls never make enemies tankier.

Enemy levels lock in when you enter a biome, so going over the limit only matters at biome entry (and rarely happens on high BC).

</details>

<details><summary><b>Fewer Scrolls in Graveyard &amp; Forgotten Sepulcher</b> (#131)</summary>

**Before**

Graveyard has 8-10 scrolls and Forgotten Sepulcher has 7-9 (versus 4-6 in other biomes at the same depth), both have the only 2-scroll timed doors, and Graveyard has up to 3 cursed chests, making other routes feel weak and pushing builds over the scroll cap.

**With the mod**

Reduces both to 6-8 scrolls (still the richest routes on average). Both timed doors now give 1 scroll like every other timed door, and Graveyard drops from 5 regular scrolls to 4 while keeping its cursed chests.

</details>

<details><summary><b>Food &amp; Flask Shop Pricing</b> (#33)</summary>

**Before**

Before the shop level multiplier, small food (15% heal) costs 600 gold, large food (50% heal) costs 1200, and Flask Recharges cost 10000.

Food shops charge full price on every Boss Cell level.

**With the mod**

Base prices are now 1200 for small food, 3500 for large food, and 5000 for Flask Recharges (before the shop level multiplier).

Food costs 1/5 price at 0 BC, 1/3 price at 1 BC, 3/4 price at 2 BC, and full price from 3 BC onward.

</details>

<details><summary><b>Boss Cells Multiply Enemy Blueprint Drops</b> (#98)</summary>

**Before**

Enemy blueprint drop rates stay flat across all Boss Cells (Common 10%, Uncommon 1.7%, Rare 0.4%, Legendary 0.03%), while cells scale 1x / 1x / 2x / 2x / 3x across 0-4 BC.

**With the mod**

Enemy blueprint drop rates now scale with the same multiplier as cells, and the Boss Cell screen updates to say "2x / 3x more cells and blueprints found on enemies".

</details>

<details><summary><b>+1x Cells and Blueprints per Boss Cell</b> (#192)</summary>

**Before**

Enemies drop 1x / 1x / 2x / 2x / 3x cells and blueprints on 0-4 BC (4x on 5 BC).

**With the mod**

Scales to 1x / 2x / 3x / 4x / 5x on 0-4 BC (6x on 5 BC) and updates the Boss Cell screen.

**Needs** Boss Cells Multiply Enemy Blueprint Drops (#98)

</details>

<details><summary><b>Reordered Conjunctivius &amp; Time Keeper Blueprints</b> (#104)</summary>

**Before**

Bosses drop blueprints in a fixed order.

- Conjunctivius drops Tonic, Cursed Sword, Counterattack, Gastronomy, Recovery.
- Time Keeper drops Ice Shard, Ice Crossbow, Velocity, Tainted Flask, Vengeance, Emergency Triage.

**With the mod**

Reorders the drop lists.

- Conjunctivius drops Recovery, Gastronomy, Counterattack, Cursed Sword, Tonic.
- Time Keeper drops Velocity, Emergency Triage, Vengeance, Tainted Flask, Ice Crossbow, Ice Shard.

</details>

<details><summary><b>Triple Blueprint Drops When Collector Has Nothing to Sell</b> (#118)</summary>

**Before**

Enemy blueprint drop rates ignore whether the Collector has anything left to buy.

**With the mod**

While the Collector has nothing you can buy and you aren't carrying a blueprint, enemy blueprint drop rates are tripled. Stacks with Mod #98 (3x at 0-1 BC, 6x at 2-3 BC, 9x at 4 BC).

**Needs** Boss Cells Multiply Enemy Blueprint Drops (#98)

</details>

<details><summary><b>Spite Sword Is an Uncommon Drop</b> (#163)</summary>

**Before**

The Spite Sword blueprint is a Legendary drop (0.03%) from Buzzcutters.

**With the mod**

The Spite Sword blueprint is now an Uncommon drop (1.7%) from Buzzcutters.

</details>

<details><summary><b>Bow and Endless Quiver Is a Rare Drop</b> (#164)</summary>

**Before**

The Bow and Endless Quiver blueprint is a Legendary drop (0.03%) from Undead Archers.

**With the mod**

The Bow and Endless Quiver blueprint is now a Rare drop (0.4%) from Undead Archers.

</details>

<details><summary><b>Gardener's Keys Are All Stomp Flowers</b> (#79)</summary>

**Before**

Only one of Promenade's three Gardener's Key rooms uses the talking stomp flower; the other two just leave the key on the floor.

**With the mod**

All three rooms use the stomp flower, and the original flower now sits on a low step instead of under the ceiling. Only the first flower you stomp in a run talks (3 stomps); the rest burst and drop their key on the first stomp silently.

</details>

<details><summary><b>Ramparts Crypt Route at 1 BC</b> (#223)</summary>

**Before**

The door from the Ramparts to the Insufferable Crypt needs 3 Boss Stem Cells.

**With the mod**

It only needs 1 Boss Stem Cell, but it lies under a floor that the Ram Rune breaks.

</details>

<details><summary><b>Every Lost Cell Spills Out</b> (#158)</summary>

**Before**

Dying caps the visual dropped cells at 30. 
YOLO caps it at 75.

**With the mod**

It's uncapped now. If you die with more than 30 cells, they also all fly out at the same time with triple the force. Enjoy!

</details>

<a id="changes"></a>

## Major Changes & Reworks

Reworks: changes how a system or fight plays.

<details><summary><b>Frontline Shield Rework (+40% Melee, 80 Cells)</b> (#8)</summary>

**Before**

Frontline Shield can only block (no parrying), absorbs 90% damage, unlocks for 5 cells, and gives passive DR. Its Legendary version has a 15% chance to roll +300% damage dealt with no downside.

**With the mod**

Enables parrying, grants +40% melee damage for 6s after a melee parry, sets block absorption to 75%, removes passive DR, and raises the unlock cost to 80 cells.

Without Mod #87, its Legendary special star is +100% damage dealt (no downside) instead of +300%.

</details>

<details><summary><b>Holding Assault Shield Parries Without Forcing a Dash</b> (#55)</summary>

**Before**

Blocking an attack within the first 0.2s of holding Assault Shield counts as a parry and forces a dash.

**With the mod**

An attack hitting your shield within the first 0.2s while held now parries without forcing a dash. Releasing the button before 0.2s still dashes like vanilla.

</details>

<details><summary><b>Legendary Stars Rework (Up to 2 Stars, Duplicates Stack)</b> (#87)</summary>

**Before**

Legendaries get 1 guaranteed starred affix plus a 15% chance for a fixed item-specific star that deletes 1-2 normal affixes. Duplicate affixes can't roll, and speed stars don't stack across gear.

**With the mod**

Removes fixed item-specific stars and affix deletion. Legendaries now drop with 1 guaranteed star plus a 17% chance for a second star from the normal pool (new drops only).

Selected stars can now roll twice and stack.

- Double/Quad Damage, Leech, Bleed/Poison on hit, and Full-HP damage (e.g., 2x Double = 3x dealt and taken, 2x Bleed = 2 stacks).
- Arrow Volley on skills/grenades adds a second 8-arrow volley in the same burst.
- Speed stars (+20% on kill/crit, +40% on skill) stack across duplicates and all equipped gear, affecting running, climbing, and rolling.

**Needs** Hide Twitch Mode From Title Menu (#143)

</details>

<details><summary><b>Multiplicative DR Stacking &amp; Uncapped Damage Reduction</b> (#10)</summary>

**Before**

Item DR stacks additively up to a 75% cap, so each extra piece cuts incoming damage by a larger share than the last (going from 50% to 75% DR halves damage taken).

**With the mod**

Item DR stacks multiplicatively with no 75% cap, so a 20% DR item always cuts your remaining incoming damage by 20%. Four 20% DR items now give 59% DR instead of 75% (64% more damage taken).

</details>

<details><summary><b>Velocity Unlimited Speed Scaling (+1% per Kill Beyond 8)</b> (#17)</summary>

**Before**

The kill-streak speed buff caps at 8 kills (+13.5% run speed at 4 kills, +27% at 8). Velocity only extends the duration from 7s to 21s.

**With the mod**

With Velocity equipped, each kill past 8 adds another +1% run speed with no cap while the combo lasts. Wall climbing (10/3x the run bonus) and ladders/chains (8/3x) scale up with the stacks too.

Minions (corpse flies, worms, spawnlings, elite helpers) don't count. (Velocity still sucks, but it's hella fun.)

</details>

<details><summary><b>Decaying Timer Stacking for Kill Speed Combo</b> (#34)</summary>

**Before**

Each kill resets the speed-on-kill timer to its default (7s, or 21s with Velocity), wasting kills made while the timer is still high.

**With the mod**

Each kill sets the timer to max(default, current + 3.5s \* 0.8^(seconds above default)). Kills at or below the default add the full 3.5s, and every second above it shrinks the bonus by 20%.

You can press 'b' to toggle Velocity's per-kill bonus to 10.5s (recommended to keep 3.5s).

</details>

<details><summary><b>Mutations Deal Their Listed DPS</b> (#57)</summary>

**Before**

+DPS mutations only add a small bonus hit on a cooldown, so you need 3+ hits/s to get their listed DPS and slow weapons only get a fraction of it.

**With the mod**

Every non-DoT hit scales as if the listed DPS were added directly to your weapon's base DPS, with a per-enemy DPS cap so multi-weapon setups can't double-dip.

</details>

<details><summary><b>Sadism Adds Its Full DPS to Every Weapon &amp; Skill</b> (#58)</summary>

**Before**

Sadism only adds its +DPS to your own weapon hits and only when standing near a burning, poisoned, or bleeding enemy.

**With the mod**

Against burning, poisoned, or bleeding enemies, every weapon and skill gets the full +DPS on its own (e.g., a 1200 DPS weapon with +400 Sadism acts like 1600 DPS), and flat-damage items get the bonus added on top. Removes the range limit.

**Needs** Mutations Deal Their Listed DPS (#57)

</details>

<details><summary><b>Melee Mutation (+60 DPS per Enemy Targeting You)</b> (#61)</summary>

**Before**

Melee gives +120 DPS once at least 2 enemies are within 11 tiles.

**With the mod**

Halves the bonus to +60 DPS, but stacks it for every enemy targeting you with no range or line-of-sight limit, except Inquisitors must be within 11 tiles (3 enemies = +180 DPS, 4 = +240 DPS). Minions (corpse flies, worms, spawnlings, elite helpers) count like any other enemy.

</details>

<details><summary><b>Blind Faith Mutation (Parries Cut Skill Cooldowns)</b> (#63)</summary>

**Before**

Survival is the only color without a cooldown-reduction mutation.

**With the mod**

Adds Blind Faith, a Survival mutation unlocked from the start. Parries cut remaining skill cooldowns using a formula similar to other cooldown mutations, at roughly half the reduction (60% cap vs. 80%).

IF YOU TURN THIS OFF
Your run stays. If it has Blind Faith, the mutation is removed and you get the slot back.

IF YOU RESTORE THE ORIGINAL GAME
Same, but a run with Blind Faith continues from the start of the biome.

</details>

<details><summary><b>Survivor's Rune</b> (#169)</summary>

**Before**

One-Shot Protection (OSP) is always active, so any hit from 25% HP or above can't kill you.

**With the mod**

Moves OSP to a new permanent rune. It spawns in a small vine-accessible room in Prisoners' Quarters on every run until collected (requires the Vine Rune, and replaces one item spawn). Already mid-run? Hold "Unlock now" on this page to grant it immediately (on Steam: in every save slot you load).

Without the rune, fatal hits kill you and the health bar won't flash. Once unlocked, OSP works normally.

IF YOU TURN THIS OFF
Your run continues with OSP always active again. If the uncollected rune is in your current biome, the run restarts from the start of that biome. If you already unlocked it, you'll keep it if you turn this back on.

IF YOU RESTORE THE ORIGINAL GAME
Same.

</details>

<details><summary><b>OSP 10-Kill Recharge</b> (#11)</summary>

**Before**

One-Shot Protection recharges after 45s or after drinking a health flask.

**With the mod**

Replaces the 45s timer with a 10-kill requirement (minions like corpse flies, worms, elite helpers, and spawnlings don't count). Drinking a health flask still recharges it.

</details>

<details><summary><b>Disengagement 25-Kill Recharge &amp; Overhead Counter</b> (#13)</summary>

**Before**

Disengagement recharges on a 120s timer.

**With the mod**

Disengagement now recharges after 25 kills instead of a timer. Remaining kills show above your head with the Disengagement icon (same style as the Curse counter, with Curse taking priority if both are active).

</details>

<details><summary><b>YOLO Saves You From Curses</b> (#16)</summary>

**Before**

Taking damage while cursed bypasses YOLO and kills you immediately.

**With the mod**

YOLO now saves you from curse deaths and clears the remaining curse counter. With the Cursed Sword, it saves you once, though you stay cursed until you drop it.

</details>

<details><summary><b>YOLO Available at Any Shop, Permanently Used Up</b> (#35)</summary>

**Before**

YOLO can only be picked at the first mutation shop of a run, and consuming it frees up the mutation slot.

**With the mod**

YOLO can be picked at any mutation shop. Once it saves you, it stays locked in your slot and greyed out for the rest of the run (like Disengagement).

**Needs** YOLO Revival Protection (+2 HP, OSP &amp; Disengagement Reset) (#5), Hide Twitch Mode From Title Menu (#143)

</details>

<details><summary><b>Malaise Rework</b> (#75)</summary>

**Before**

10/10 Malaise kills you in 1-2s through OSP and forcefields, can stack past 10/10, and gives no log warning.

10/10 Malaise ticks also wipe out your orange Rally bar.

**With the mod**

Caps Malaise at 10/10 and changes 10/10 damage to a flat 1% max HP/s (ignores DR and +damage taken, blocked by Disengagement).

Logs "Malaise infection level: LETHAL!" at 10/10.

10/10 Malaise ticks no longer affect your Rally bar.

**Needs** Disengagement 25-Kill Recharge &amp; Overhead Counter (#13), Hide Twitch Mode From Title Menu (#143)

</details>

<details><summary><b>Sepulcher Darkness Rework</b> (#12)</summary>

**Before**

Darkness ramps up exponentially to 100% max HP/s within seconds, and its damage wipes out your orange Rally bar.

Darkness starts hurting after 12s without light, and each kill clears 11% of built-up darkness.

**With the mod**

Sepulcher darkness starts at 0.1% max HP/s, climbs fast at first and then levels off (3.1% at 2s, 6.1% at 5s, 9.1% at 10s, never above 18.1%), and no longer affects your Rally bar. While it doesn't hurt you, it goes back down at the same speed.

Darkness starts hurting after 10s. Each kill clears 25% of built-up darkness, which always stops the damage for about 2.5s.

</details>

<details><summary><b>Conjunctivius Rework (2 Tentacle Waves, Spike Barrage Nerf, -20% HP)</b> (#22)</summary>

**Before**

TENTACLES
- 3 waves at 90% HP (3 tentacles), 63% (4 + sweeps), and 31% (5 + sweeps).
- Each tentacle kill levels up survivors (capped at level 3, boss damage doesn't level them) with speed x2 / x3, stun resist 0.4 / 0.6, +1 HP tier per level, recovery x0.75 / x0.5, and sweep CD x0.5 / x0.
- Sweeps sink near-instantly on contact with their stab still ready, often causing an instant stab.
- A stab can come from behind you, where your shield doesn't block it.
- Parrying a sweep doesn't stop or stun it.

SPIKE BARRAGE
- 20s cooldown. Removes platforms during her mega spike volley and fires fast spikes over 5s.

HEALTH
- 4096 base HP (tier-scaled), the same as the Concierge.

**With the mod**

TENTACLES
- 2 waves at 63% HP (4 + sweeps) and 31% (6 + sweeps). The 90% wave is removed.
- Uncapped level-ups with harmonic diminishing returns (k-th kill = 1/k of 1st-kill buff). At 1 kill: speed x1.90, stun resist 0.30, +10% HP, recovery x0.875, sweep CD x0.75. At 4 kills: speed x2.88, stun resist 0.41, +21% HP, recovery x0.74, sweep CD x0.48. At 5 kills: speed x3.06.
- The camera zooms out to 0.8 during tentacle waves (was locked at 1.0) and tracks the farthest tentacle instead of only you.
- Sweeps put that tentacle's stab on a 2s cooldown on hit or parry.
- Parrying a sweep stops and stuns the tentacle like a parried stab.
- A tentacle goes for its stab in front of you, walking on under you if it has to, so a shield held while standing still parries it.
- Sweeps show a '!' and pause 0.32s underground before emerging if you are within 10 tiles.
- Tentacle damage +5: stab 5 -> 10, sweep 8 -> 13.

SPIKE BARRAGE
- 15s cooldown (was 20s), and platforms stay up during her mega spike volley.
- Fires 20% slower (every 0.31s), spikes fly 50% slower, and the volley lasts \~8s (26 waves).
- The camera stays zoomed out until she moves again after the volley.
- All green spikes have a 50% smaller hitbox.

HEALTH
- 3277 base HP (-20%). Tentacle chip (3% max HP) and hit cap (5% max HP) scale down with it.

**Needs** Hide Twitch Mode From Title Menu (#143)

</details>

<details><summary><b>Boss +Damage Affixes Ignore the Damage Cap</b> (#149)</summary>

**Before**

On bosses (and Conjunctivius tentacles), extra damage from +damage affixes is cut down by the boss damage cap like normal damage.

**With the mod**

On bosses, +100%, +300% and cursed (+40%) damage affixes ignore the cap completely (x2, x4 and x1.4 damage), since they also raise the damage you take. Other +damage affixes give half of their bonus (+80% = +40%). Never less than vanilla.

</details>

<details><summary><b>Boss Damage Cap Follows Weapon DPS</b> (#157)</summary>

**Before**

Bosses have a soft damage cap (usually around 5%) that applies heavy DR based on per-hit damage, penalizing slower weapons.

**With the mod**

Scales the damage cap with weapon attack speed, normalized against Twin Daggers, so weapons with the same DPS deal the same boss damage regardless of swing speed. Grenades, skills, turrets, and DoT keep the normal cap.

**Needs** Mutations Deal Their Listed DPS (#57)

</details>

<details><summary><b>Timed Doors Give Dual Scrolls, Biomes Get the Scroll of Power</b> (#92)</summary>

**Before**

Timed-door rooms contain a Scroll of Power.

**With the mod**

Swaps each timed door's Scroll of Power with one of the biome's Dual Scrolls, keeping total Scrolls of Power and Dual Scrolls unchanged. (The timed door gets the biome's first Dual Scroll, which has a 17% chance to include your main stat.)

</details>

<details><summary><b>Clearance Tag (Replaces Merchandise Categories)</b> (#127)</summary>

**Before**

The Graveyard's Merchandise Categories upgrade lets you pick an item category in shops.

**With the mod**

Replaces it with Clearance Tag, which makes one random item in every non-food shop 50% off, marked with a hanging sale sign. Restocking picks a new discounted item.

</details>

<details><summary><b>Castle Doors Take Gardener's Keys</b> (#174)</summary>

**Before**

The three locked doors in High Peak Castle require Moonflower Keys, earned by carrying each Gardener's Key to hidden rooms in Ramparts, Graveyard, and Forgotten Sepulcher.

**With the mod**

The three Castle doors now open directly with Gardener's Keys from Promenade of the Condemned, and the hidden Moonflower Key rooms are removed.

</details>

<a id="cheats"></a>

## Cheats

Skips normal progression.

<details><summary><b>Choose Your Starting Weapons</b> (#212)</summary>

**Before**

The starting gear in Prisoners' Quarters rolls randomly.

**With the mod**

On the Scribe's Weapons page (also accessible via Pause > Progress), use the scroll keys to highlight an unlocked weapon and press Activate to lock it in for the start of every run. You can set one melee weapon, one ranged weapon, and one shield; press Activate again to reset a slot to random.

Changing a slot before leaving the starting area restarts Prisoners' Quarters with the new gear; changing it later takes effect on the next run.

**Needs** Better Scribe Menu (#126)

</details>

<details><summary><b>Conjunctivius All Blueprints Drop (First Kill)</b> (#21)</summary>

**Before**

Bosses only drop one blueprint per kill, taking 5 separate runs to get all of Conjunctivius's blueprints.

**With the mod**

Bosses drop all of their unowned blueprints at once on kill.

(Archived from before the Conjunctivius rework. Press Ctrl+Shift+H in the GUI manager to show scrapped/experimental mods, though they aren't recommended.)

</details>

<details><summary><b>Clock Tower Bells in Any Order</b> (#49)</summary>

**Before**

The Clock Tower's secret bells must be rung in one fixed order, and hitting the wrong bell resets them all.

**With the mod**

Bells can be hit in any order without resetting. Ringing all of them drops the Tower Key like vanilla. (Made before Mod #73.)

</details>

<details><summary><b>Respawn at Biome Start on Death (Practice Mode)</b> (#25)</summary>

**Before**

Dying deletes the run and sends you back to Prisoners' Quarters.

**With the mod**

Dying restarts you at the start of the current biome.

Adds a toggle under Options / Gameplay / Practice mode.

**Needs** Hide Twitch Mode From Title Menu (#143)

</details>

<details><summary><b>Developer Console</b> (#159)</summary>

**Before**

The game's built-in developer console still exists, but its cheat commands are disabled.

**With the mod**

Re-enables console commands during a run. Press Ctrl + Shift + F1 to open it, enter a command, and press Enter (most commands close the console automatically; Esc also closes it). Changes to gold, cells, and stats save with your run.

Example commands:
gold 5000: add gold
cells 500: add cells
life 5000: set HP (until your gear changes)
tiers 10 5 5: set Brutality, Tactics, and Survival
ilevel 10: set your gear level
perk: pick mutations
curse 10: apply curse stacks
tourist: toggle enemies ignoring you
save / load: save, or reload your last save
help: list all commands

</details>

<a id="extras"></a>

## Extras

Optional extras: harder or different ways to play, and extra info.

<details><summary><b>Scroll Menu Shows Real Net Scroll Value</b> (#64)</summary>

**Before**

The scroll menu only shows raw HP and damage gains, hiding the enemy scaling penalty when you go over a biome's scroll cap.

**With the mod**

Adds a line to each scroll showing its real net gain against the next biome after over-limit scaling (e.g., Next biome: +6% dmg, +22% EHP), or how many free scrolls you have left before scaling starts. Works with Mod #66 on or off.

</details>

<details><summary><b>Scroll Menu Shows Remaining Biome Scrolls</b> (#114)</summary>

**Before**

Nothing indicates how many Scrolls of Power are still left in the current biome.

**With the mod**

Adds a second line to the scroll menu title reading "Scrolls left in this biome: 2/4" (counting pedestals plus scrolls held or dropped by enemies, with the scroll you're picking already subtracted). Timed-door scrolls aren't counted, and "(+timed door)" appears while one is still available.

The line turns green when you have them all.

The count also shows above your head for a few seconds after you pick, so you can't miss it when you confirm quickly.

The equipment menu always shows the count at the top right, next to a scroll icon. Biomes without scrolls show nothing there.

</details>

<details><summary><b>Timed Doors +1 Minute per Biome &amp; Always-Running Timer</b> (#67)</summary>

**Before**

Vanilla timed door limits are 2:00 (PQ exit), 8:00 (Ramparts/Ossuary), 15:00 (Black Bridge), 17:00 (Stilt Village), 19:30 (Graveyard), and 26:00 (Sepulcher). The timer pauses in passages, shops, secret/lore/treasure rooms, and the starting room.

**With the mod**

Adds +1 minute per biome cumulatively (Biome 2 +1m, Biome 3 +2m, up to Biome 6 +5m), making the new limits 3:00 for Promenade/Toxic Sewers (4:00 with Mod #1), 10:00 for Ramparts/Ossuary, 18:00 for Black Bridge exit, 21:00 for Stilt Village, 23:30 for Graveyard, and 31:00 for Forgotten Sepulcher.

The run timer now stays running everywhere except the starting room before the first door, pause/pop-up menus, cutscenes, and after death. (For fun, not recommended unless you're experienced.)

</details>
