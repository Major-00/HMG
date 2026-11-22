# The quiet UI (second pass, Nov 10)

The first pass was too bright, pulled the eye off the game and mixed too many colours. This pass replaces it everywhere. The screenshots are from a play test at phone-landscape size; everything in them works.

| File | What it shows |
| --- | --- |
| `01_hud.jpg` | The HUD: one small dark pill for the three stats, four identical side tiles, a hand slot, a tip |
| `02_shop.jpg` | The Shop: neutral rows, green only on what you can buy now, a slim blue bar on the tier you use |
| `03_settings.jpg` | The new Settings menu: sound level (minus, pips, plus) and four switches |
| `04_index.jpg` | The Index: one dark card for every creature; rarity is the thin rim and one word |

## The rules it follows now

1. **One surface.** Every menu, row, card, toast, tip and HUD tile is the same deep navy family with a thin edge. No coloured blocks.
2. **Off-white type, no outlines on menus.** Text is off-white or a dim grey-blue. Only text over the world keeps a thin dark edge.
3. **One accent: soft sky blue.** It marks what is selected or switched on (a tab, a switch, the tier you use, a volume pip).
4. **Job colours stay small.** Cash green, Lob Power blue, Stardust gold appear as a dot (later an icon), never as a whole line of text. Rarity is a thin rim and a word.
5. **Green means "you can buy this now"** and nothing else. Red appears only when the pointer is on Close, or on "Sure?".
6. **It moves when touched.** Buttons lighten under the pointer and press in; rows lift; switches slide; menus pop open, close on Escape or a tap outside, and only one is open at a time. Each has a sound key (silent until the sounds are uploaded).

The stats pill went from three lines of coloured italic text to a 196 by 94 pixel block; the side buttons from two bright pictures and a word tile to four 54-pixel tiles.

## ForgeGUI candidates

Made in the same look, three options each, in `assets/forge/ui2/`:

| Piece | Files | What it is |
| --- | --- | --- |
| Toggle | `Toggle_1.png` to `_3.png` | A switch, off and on side by side |
| Volume | `Volume_1.png` to `_3.png` | Minus, a slider bar, plus |
| Shop row | `ShopRow_1.png` to `_3.png` | An empty table row: picture slot, name area, price button |
| Index card | `IndexCard_1.png` to `_3.png` | An empty card: picture window and name plate |
| Menu window | `Panel_1.png` to `_3.png` | A window with a title bar, Close and a scrollbar track |
| Tabs | `Tabs_1.png` to `_3.png` | Selected and unselected |
| Side-button icons | `IconIndex_`, `IconShop_`, `IconCreatures_`, `IconSettings_` `1.png`, `2.png` | Off-white line icons for the four HUD tiles |

The loop looked at option 1 of each of the first six; they match the screenshots' navy and blue. The menus are drawn by code today, so they already look like the screenshots without any upload. The candidates are for where art beats code: the icons first (the four side tiles and the three stat dots), then the picture slots in the Shop rows and Index cards once creature and launcher pictures exist.

## What to decide

1. Is this the direction? If it is still too much (or now too plain), say which way to move it.
2. Pick an icon option for each of the four side buttons, upload them to the group and put the IDs in `loop/IMPORT_QUEUE.md`.
3. The earlier bright stat icons (`assets/forge/ui/`) no longer fit. The loop suggests redoing them as small off-white-and-one-colour marks; say yes and it will.
4. The Index and Creatures buttons' old art (the bright book and feather) is no longer used.

The first pass's review (`loop/REVIEW/ui_g4/`) is replaced by this one.
