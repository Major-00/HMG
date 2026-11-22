# G4: the UI look (first pass)

Screenshots from a play test at phone-landscape size (1322 × 529). Everything here works; this review is only about how it looks.

| File | What it shows |
| --- | --- |
| `01_hud_and_toast.jpg` | The HUD: Lob Power, Stardust and Cash stacked bottom left, the Index and Shop buttons on the left, Creatures on the right, and a toast at the top right |
| `02_shop_menu.jpg` | The Shop menu: the Launchers shelf (the Orbs shelf is below it, scrolling) |
| `03_lob_rings_sign.jpg` | The Lob Rings sign in the world, during a doubled run ("x2 for 4 hits") |
| `04_creatures_menu.jpg` | The Creatures menu: best earner first, Lock and Sell on each row, "10 / 10 at home" |
| `06_open_orb_button.jpg` | The Open Orb button on the Reveal Cloud (our own, in place of Roblox's prompt) |
| `07_tip_and_hand_slot.jpg` | A first-session tip, and a creature in its hand slot after the reveal |
| `08_leaderboard_wall.jpg` | The leaderboard wall: Longest Launch (this week), Luckiest Catch, the Next Update countdown |
| `05_index.jpg` | The Index: a tab per biome and a Hidden tab; revealed creatures in their own two colours, the rest "???" on a frame in the rarity's colour |

## What follows the rules already

- Kanit italic on every number that counts (the three stats, prices); M PLUS Rounded 1c on names, titles, buttons and the toast.
- Cash mint, Lob Power sky blue, Stardust soft gold, yes-buttons grass green, Close red.
- One deep-navy tile for menus, rows and toasts. No stud texture on anything new.
- One number format (1.23K, $90.5K, $2.6M).

## What to approve, or mark to change

1. **The navy tile and panel style** (menu, rows, toast, the plain Shop button): keep as the base for every menu?
2. **The stat stack as words** ("Lob Power 1.23K", "Stardust 72", "$90.5K"). The plan wants icons (Power, the Stardust star with two small ones, Cash). Until icon art exists the stats are words. Keep words, or wait for icons?
3. **The two old buttons.** The Index book and the Creatures feather are still the Nov 7 art; the feather has the stud texture baked in, which the Nov 9 rule removed. A no-stud feather exists in `assets/ui/old/CreaturesButton_nostuds.png` and needs uploading (it's in `loop/IMPORT_QUEUE.md`).
4. **The Shop button** is a plain navy tile with the word "Shop" until the red basket art exists.

5. **The Index cards have no pictures.** A revealed creature is its name on its own two colours; an unrevealed one is "???". The plan asks for silhouettes, which need the real models (or icons). Fine as a stand-in?

6. **The leaderboard wall's text is small** from the middle of the hub. Three columns on one board leave little width. Options: keep it (players walk up to it), or give each board its own panel in the map.

## Icon candidates (added later on Nov 10)

Three options each, made through ForgeGUI in the game's style, in `assets/forge/ui/`:

| Icon | Files | The loop's note |
| --- | --- | --- |
| The Shop button (red basket on a navy tile) | `ShopButton_1.png` to `_3.png` | Option 1 is clean and reads small |
| Lob Power | `IconPower_1.png` to `_3.png` | Option 1: a sky-blue orb with a swoosh |
| Stardust | `IconStardust_1.png` to `_3.png` | Option 1 has the one star with two small ones, but it is strong yellow, not the soft gold the rule asks for. Pick one and say whether to redo it paler |
| Cash | `IconCash_1.png` to `_3.png` | Option 1: a stack of mint-green notes, no symbol |

The loop looked at option 1 of each only. Pick one of each (or ask for a redo). Then upload the picks to the group and put the IDs in `loop/IMPORT_QUEUE.md`: the HUD swaps its words for the icons as soon as the IDs are in. They can't be shown inside Studio before they are uploaded.
