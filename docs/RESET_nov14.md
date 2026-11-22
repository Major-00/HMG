# The elemental reset (Nov 14, 2026)

The source of truth for **Throw a Element**. Decided by the developer and his co-founders on
Nov 13 and 14. Where `docs/Implementations.md`, `docs/Design.md`, `CLAUDE.md` or `LOOP.md` disagree
with this file, **this file wins** until those are rewritten to match. The team's Game Plan doc
(claude.ai) carries most of this already; today's later decisions (limited creatures, Luck back,
element abilities, the bench press, the meter, orb cores out) are only here and in the Math page.

Numbers: the Math page (https://claude.ai/artifact/3CWakEX4dXNSqk5bnh5dG2) holds every price and
ability value below, replayed by a simulated player. Use its numbers; don't invent new ones.

## Name and words

- The game is **Throw a Element**, tagline **for creatures**. The old name was Lob an Orb!. (Nov 21, the developer: the name is "Throw a Element", as on the Roblox experience, not "Throw an Element".)
- The word on screen is **throw**: "Throw Power", "TAP TO THROW". The old rule "the word is lob,
  never throw" is retired with the old name.
- The Nov 3 naming rule that kept "Throw" off-limits is deleted.

## The core loop

Train, throw, trap, carry home, release, earn, upgrade, throw farther.

1. **Train** on the bench press outside your home. Every rep adds Power; every throw adds +1.
   Power sets how far a throw reaches, so it decides the biome you catch in.
2. **Throw.** Step into the throw lane and tap anywhere. A power meter rises and falls beside the
   player with "TAP TO THROW" (the way Throw Food For Animals does it): every tap throws, and where
   the meter sits when you tap adds a small Power bonus to that throw. **No tap ever misses.** This
   timing bonus is a deliberate change to the old "no timing" guardrail (decided Nov 14). There is
   no charge-up and no on-screen throw button.
3. **Flight.** The element flies with its trail; the camera rides it. A **Luck counter** climbs as
   it flies, in the colour of the rarity it has reached, with the biome's name; at the landing it
   shows the final multiplier. Biomes are announced by an effect as the throw crosses into them.
4. **The trap (creature's-eye view).** Every throw catches. The camera cuts to a wild creature's
   eyes near the landing: it looks around (longer the rarer it is), spots the element hurtling at it,
   and is engulfed (a bubble for water, an ice block for ice). The screen fills with the element
   and the trap glows in the rarity's colour. Creatures are never placed in the lane; the POV is
   the only place you see a wild one.
5. **Return.** The trap hardens into a crystal of the element and flies back to the player's
   raised hand. Inside, only a silhouette shows, glowing in its rarity's colour. It waits in a hand
   slot. Hand slots: 3, plus Ice's bonus while Ice is equipped.
6. **Release (the reveal).** The player walks home, taps the trap's card and taps anywhere in
   their home. The trap breaks in its element's way (the bubble pops, the ice shatters, the vines
   unravel, the crust melts) and the creature bursts free. Common and Uncommon breaks are quick;
   from Rare up the build-up grows step by step (the reveal ladder: tint, dusk, near night for
   Mythic), then a burst in the creature's colours and its card. Placing stays the player's own
   action: never automated, skipped or sped up. Neighbours see the burst.
7. **Earn.** Creatures earn Cash every second in your home, and for 2 hours offline.
8. **Upgrade.** Cash buys bench tiers, home upgrades and element tiers.
9. **Fuse.** Three of a kind go into the **Fusion Machine** in the middle of the hub (the Reveal
   Cloud's old spot). Same rules as built Nov 12: Common and Uncommon trios become Golden, three
   Goldens a Diamond, Rare and Epic trios fuse up a rarity, a Legendary trio gives a different
   Legendary, the hidden chance on top, the Isle Turtle recipe unchanged.

Why the creatures are trapped: wild winged creatures are restless and can't be approached; the
element stills them long enough to bring them home, where they settle. The release is a burst of
freedom, not a jailbreak.

## Training: the bench press

- One bench at each home, outside the front, where the Lob Rings stood. Walk into its zone to
  start, jump to leave, no buttons; only the owner trains there.
- **The animation is a real press, in sync with the machine:** lie back, unrack, lower the bar to
  the chest, press to lockout; "+N Throw Power" pops at lockout. One rep every 2 seconds at every
  tier (the Math depends on it). What changes by tier is what you see: more plates, the bar flexing
  more, a slower lowering inside the same 2 seconds. Most games show a token motion that doesn't
  match the machine; we don't.
- The plates are tinted in the player's equipped element. White headphones go on the avatar while
  training.
- A moving ×2 target appears now and then; tapping it doubles the next few reps. Missing costs
  nothing. A permanent 2× Power is never sold.
- Full speed up to the strength of the farthest biome reached, a quarter speed past it.
- Tiers: Power a rep +1, +2, +3, +5, +8, +13; prices free, 7.1K, 77K, 2M, 3.6M, 9.4M Cash.

## Elements

Six elements, **one equipped at a time**, swapped freely. Each masters one part of the loop; none
is better than another, and each keeps its own distinct look (charge in the hand, flight and
trail, trap, break). Reaching a biome unlocks its element at the blue stall; each has five tiers
bought with Cash (the first buys the element). Elements are never sold for Robux.

| Element | Unlocked at | Masters | Tiers 1 to 5 | Prices (Cash) |
| --- | --- | --- | --- | --- |
| Water | Start (tier 1 free) | The trap: Luck | ×1, ×1.15, ×1.3, ×1.5, ×2 | free, 180K, 3.8M, 11M, 30M |
| Wind | Windy Highlands | The throw: reach | ×1.05, ×1.1, ×1.15, ×1.2, ×1.25 | 4.6K, 84K, 1.9M, 4.3M, 11M |
| Ice | Tundra | The carry: hand slots | +1, +1, +2, +2, +3 | 77K, 730K, 3.9M, 12M, 29M |
| Nature | Jungle Ruins | The catch: double-trap chance | 5%, 10%, 15%, 20%, 25% | 97K, 2.2M, 7.6M, 14M, 30M |
| Crystal | Coral Reef | The fuse: hidden chance | ×1.1, ×1.2, ×1.35, ×1.5, ×1.75 | 2.5M, 7.2M, 14M, 26M, 53M |
| Magma | Geyser Flats | The home: Cash | ×1.1, ×1.2, ×1.35, ×1.5, ×1.75 | 7.6M, 11M, 22M, 30M, 70M |

- Each effect applies only while that element is equipped (Crystal: when equipped at the moment
  of the fuse). Ice's extra slots only fill while Ice is equipped; traps already held stay held.
- A tier steps up the same element's look (brighter, bigger, a new accent), never a new design.
- Traps: water bubble, wind tornado, ice block, nature vine wrap (loose, never cocoon-shaped),
  crystal geode, magma cooling crust. Every trap ends as something solid you can hold.
- Lightning and Cosmic are expansion slots for later biomes.
- **Open:** the final look of each element (Gate G3, the developer's). Build Water first, Wind
  second, the rest as placeholders until their looks are approved.

## Luck

Luck is back. It multiplies the weight of Rare and up: `min(1 + distance × Luck a stud, 8) ×
Water (while equipped)`. Shown on the counter during flight. Rarity weights at the start of the
lane: Common 66.5%, Uncommon 27.7%, Rare 4%, Epic 1.6%, Legendary 0.2%, Mythic 0.02%. The 50%
biome lean, the Mythic pity (1,050 catches) and the Sky Whale pity stay.

## Homes and upgrades

Unchanged: 10 slots up to 15, Cash per second, 2 hours offline, place by tapping anywhere in your
home, sell from the feather panel. Home upgrade prices: 13K, 89K, 1.9M, 2.6M, 6.6M Cash.

## Monetization

- **Robux buys:** 2x Cash, VIP, Cash packs, timed boosts, the starter pack, and **limited
  creatures**.
- **Limited creatures** replace the limited pets. Each limited crystal holds 7 creatures with
  their odds shown and the same 1 to 3 star ranking, sold as 1, 3, 10 and 50 crystals (the shape
  of the reference shop screenshots the developer shared). They are rare creatures that live in
  your home. They have their own page outside the Index, so finishing the Index never needs Robux.
  Odds are always shown before purchase; where Roblox restricts paid random items (PolicyService)
  a fixed-price direct buy has to exist instead. **Open:** their Cash a second (the Math models
  2 × 120, the Legendary rate) and the first set's designs.
- **Cut:** the Glowing Aurora Ribbon, the Limited Orb, special orbs (Lucky Swing), Server Luck,
  the Lucky pass, 2x Power, Stardust packs.
- **Never sold:** Power, distance, elements, hand slots, Auto-Throw, fuse luck, Mythics.
- "Can we tempt you?" stays the only pop-up (rare, skippable, never in the first session, never
  over a throw, a catch or a release).

## Creatures

The 60-creature roster and the four hidden creatures stay, in the toy style. **The orb core is
removed from every creature** (option D minus the core: the diamond eye by rarity, the feather-tip
bands and the heroic proportions stay). Eyes by rarity, sizes, movement types and Greet moves
unchanged.

## Cut entirely

The bat and the swing (fungo, swing tiers, swing streak), launchers (all models, prices, the
drawn-launcher look), the orb (model, glow, orb tiers, orb skins), the Reveal Cloud and its E
prompt, the Orbag, Stardust, the trail shelf and lob abilities, the charge-up, the Lob Rings, the
pitching machine, the limited pets.

## Unchanged

The Bible (efficiency and performance first), the map and hub, the six biomes, homes, Cash, the
roster, fusing rules, the event pad and sky event, touch = studs / see = paint, the UI fonts and
colours by job (minus Stardust), the "Can we tempt you?" rules.
