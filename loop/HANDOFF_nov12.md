# Handoff, Nov 12: four pieces of work

For Claude Code, working in this repo (`/Users/majorm/HMG`). Read `CLAUDE.md`,
`docs/ARCHITECTURE.md` and `docs/Implementations.md` first: they hold the rules, the pipeline and
what's built. This file says what to do next and where the things you need are.

**Out of scope:** monetization, and the launcher roster (which launchers exist, their looks
and prices). The developer is handling both separately. Piece 1b below changes what a
launcher does, not which ones there are.

## House rules

- The developer commits and publishes himself. Don't commit, push or publish.
- Never delete backups, and ask before deleting any file on his computer.
- On screen it's always "lob", never "throw".
- Assets are uploaded to the group (id 863204023), never a personal account.
- Play tests run on a throwaway save, never the real one: set the Workspace attribute
  `LoopTestSave = "<name>@<os.time() it expires>"` before pressing Play (`DataService`), and use
  `ServerStorage.LoopDebug` (`DebugService`) to read or set save keys. Clear the attribute after.
- Don't change a decided rule, a price, the odds or a Math number on your own. Build, measure,
  and bring the decision back.

## State of things (so nothing has to be rediscovered)

- **Studio sync.** The Rojo sync into Studio was found disconnected on Nov 11: two edits had to
  be applied to the scripts inside Studio by hand. Check it first. A quick test: compare a
  script's `Source` length in Studio with the file's size.
- **The roster.** `src/shared/Config/Creatures.luau`: 64 rows, one per creature (60 catchable in
  a pyramid of 17 Common, 15 Uncommon, 13 Rare, 8 Epic, 4 Legendary, 3 Mythic, ten per biome,
  plus four hidden ones with biome 0). Each row has its id, name, rarity, biome, movement type,
  rig, **size** in studs, two colours, and `tall` for the birds sized by standing height.
  `Creatures.key` is the CamelCase name the models and clips go by.
- **The models.** All 64 are in the place, not the repo: `ReplicatedStorage.CreatureModels`, one
  Model per creature named by its key (skinned MeshParts, a `<Key>_Glow` Neon mesh for eyes and
  orb core). The 32 Commons and Uncommons also have `<Key>_Layer` (used for Golden and Diamond)
  and the older `<Key>_Golden` / `<Key>_Diamond`. Their sources are `MaP/creatures/<name>.py`
  (Blender), exported by `MaP/tools/toy_export.py`; asset ids are in
  `MaP/creatures/export/_assets.json`, `_variant_ids.txt` and `_layer_ids.txt`.
- **The clips.** `src/shared/CreatureAnims/<Key>.luau` (64 files), played by
  `shared/CreatureAnimator` on the bones.
- **How a creature is built in game.** `shared/CreatureLook.build(species, golden?, diamond?)`:
  clones the template, puts its pivot at its feet and scales it to the creature's size. It's
  used at home (`CreatureService`, moved by `HomeController`), in the hand (`HandController`),
  at the Reveal Cloud (`RevealController`) and in the fuse scene.
- **Known scaling trap.** `Model:ScaleTo` is absolute, and most templates are at import size
  (hundreds of studs) at scale 1, while a few were already scaled down (the Rooster's template
  is at scale 0.01). Any code that rescales a built creature has to multiply by
  `model:GetScale()`. Two such bugs were fixed on Nov 11: the creature held in the hand and the
  creature popping out at the Reveal Cloud both came out about 220 studs tall.
- **Fusing** was built on Nov 12 (`shared/Fusing`, `CreatureService` FuseCreatures,
  `RevealController`). Not built: the Put back button, and stopping the lob while carrying three.
- **Known and not part of this handoff:** colours a little brighter than in Blender, feet
  sliding (walk speeds not matched to the cycles), the Greet clip when an owner comes home.

## 1. Every lob catches a creature, with the new odds and the biome lean

**Why.** Today a lob either catches (25% chance, a catch guaranteed after 8 misses) or lands
with nothing. The developer wants the empty landing gone: it's a wait that gives the player
nothing, and the games this is modelled on catch every time. This is the reason players came.

**What to build (all decided Nov 12, modelled on the Math page).**

1. Every landing is a catch. Remove the no-catch landing and its hold
   (`Tuning.Catch.CHANCE`, `PITY`, `Tuning.Reveal.SHORT`, and the paths that use them in
   `CatchService` and the catch scenes on the client). Distance still decides the biome and
   the Luck.
2. The odds. The landings that used to be empty become Commons and Uncommons, so duplicates
   (and fusing) come fast while Rare and up arrive at about the same hour as before. Rarity
   weights at Luck 1: Common 66.5, Uncommon 27.7, Rare 4, Epic 1.6, Legendary 0.2,
   Mythic 0.02 (Luck still multiplies Rare and up). Mythic pity: 1,050 catches (was 700).
3. Which creature (the lean). When the orb opens, half the time the creature is one of the
   landing biome's own creatures of the rolled rarity; the other half it's any creature of
   that rarity, as now. If the biome has none of that rarity, it's any. Today
   `CreatureService.rollSpecies` rolls from every creature of the rarity; the orb already
   carries `biomeIndex`. The Mythic pity still opens as a Mythic the player doesn't own.
4. The first three of a kind is never scripted. The one-time "fuse" tip already fires when it
   happens (`RevealController`, `Tips.fuse`); make sure it still does.

**Keep as they are:** Luck, the first-catch rule, and the rule that full hands stop catching
while the lob itself is never blocked.

**Measure and report** (don't change the hand-slot count or the scene lengths on your own):

- seconds from one lob to the next, for a Common catch and for a Rare-or-better catch
- how many lobs before the player has to walk, and how long that trip takes
- what the player does with full hands, and whether it's clear what to do
- minutes to a new player's first three of a kind over a few fresh test saves (the model
  says about 5 for a typical player, 8 for an unlucky one)

## 1b. Launchers become looks

**Why.** Power already comes almost entirely from training, so the launcher multiplier was the
only lob-side thing that bought distance. The developer wants one clear loop: train to reach
farther, lob to catch. Launchers as looks can also go in bundles without selling distance.
What the launchers look like and how many there are is out of scope (the developer is doing
the roster); this piece is only the numbers.

**What to build.**

- A launcher no longer multiplies reach: reach = Power alone (`Formulas.reach` /
  `Formulas.distance`, `Tuning.Launchers[*].mult`). Owning and equipping launchers stays as
  it is, as a look.
- Rescale the lane to Power (`Tuning.Reach.BIOMES` and the cliff): the biomes start at 8, 60,
  370, 4,000 and 13,500 Power, the closing cliff at 36,000. The top swing tier moves from
  45,000 to 36,000 Power so it still arrives with the cliff.
- Move the launcher prices onto the rings so Cash keeps its weight. Ring prices become
  0, 9,500, 122,000, 2,720,000, 11,000,000, 29,000,000. Launcher prices are the developer's
  to set with the new roster: leave the current ones in place and flag them in your report.
- Existing saves: nobody loses a launcher they own. Check that a save with a high launcher
  tier doesn't land somewhere odd after the rescale, and say what you found.
- Update the offline tests in `tools/tests/run.luau` that pin the old numbers.

## 2. Creature sizes

**What the developer saw (Nov 12).** In his home, with the Penguin, Rooster, Ostrich and
Peacock side by side: the Penguin looks right, about 1.5 times his avatar's height. The
Ostrich looks tiny beside the avatar, and the Penguin looks bigger than both the Ostrich and
the Peacock. That is not what was intended: an ostrich should stand well over a penguin.

**What was measured (Nov 12, all 64, built by `CreatureLook.build` in Studio).** Every
creature comes out at exactly the number in its row of `Config/Creatures.luau`. Nothing was
lost on import. Examples (width x height x length, studs):

| Creature | Row says | Built |
| --- | --- | --- |
| Penguin | 7 tall | 4.2 x 7.0 x 4.5 |
| Ostrich | 7 tall | 2.3 x 7.0 x 4.9 |
| Peacock | 9 long | 3.1 x 6.8 x 9.0 |
| Rooster | 6 long | 2.1 x 5.2 x 6.0 |

**So the cause is the sizing rule, not a bug.** A creature is sized by its longest reach: nose
to tail, or standing height for the `tall` ones. That reach includes long necks, legs, tails
and trains. The Ostrich's 7 studs are mostly neck and legs, so its body is small and thin
(2.3 wide), while the Penguin's 7 studs are all body (4.2 wide). The Peacock's 9 studs are
mostly train. Both the Ostrich and the Penguin are Common with the same number, so the rule
makes them the same height and the bulkier one reads as bigger. Expect the same on every
long-necked, long-legged or long-tailed creature (Crane, Flamingo, Secretary Bird, Swan,
Golden Pheasant, Bird of Paradise, Feathered Serpent and others).

**What to do.**

1. Work out a sizing measure that follows what the eye reads as size: the body's bulk, not the
   farthest tip. One way: measure each creature's torso (the blocks on its Body bone, from the
   Blender spec or the mesh) and size creatures so the torso grows with rarity, then let necks,
   legs, tails and wings fall where they fall. Check the result against what the animals are
   really like: an ostrich over a penguin, a peacock's body not smaller than a rooster's.
2. Keep the Penguin where it is: the developer confirmed it (about 1.5 times the avatar).
3. Keep rarity readable: a higher rarity should still look clearly bigger than the one below
   it, and a Mythic must still fit inside its home. The table below is the current ladder by
   longest reach; treat it as the thing being replaced, not a constraint.
4. Before changing any number in `Config/Creatures.luau`, bring the developer a lineup: every
   creature beside the avatar at its proposed size, grouped by rarity, with the old and new
   numbers. He approves the sizes; then apply them and update the ladder in
   `docs/Implementations.md` and the size rule in `CLAUDE.md` and the toy-creature notes.
5. Then check every place a creature appears (home, hand, Reveal Cloud for you and for another
   player, fuse scene, icons) at the new sizes. The home has 15 slots: make sure big creatures
   still fit and don't overlap badly.

**The ladder today** (docs/Implementations.md; the avatar is 5 studs tall):

| Rarity | Size by longest reach |
| --- | --- |
| Common | 6 to 9 studs |
| Uncommon | 9 to 11 |
| Rare | 11 to 15 |
| Epic | 15 to 20 |
| Legendary | 20 to 25 |
| Mythic | 25 to 30 |

## 3. The Index shows the whole roster

**What the developer wants.** Opening the Index shows every creature in the game from the
start. One the player hasn't revealed shows as its own shape blacked out: a silhouette of the
real model, with no name (a "?" or nothing at all). Once revealed, it shows in colour with its
name and count.

**Where it is now.** `CollectionController`: the Index is one scroll, biome by biome, then the
hidden creatures. An unseen creature is "???" over a plain dark circle. A seen one isn't the
creature either: `portrait()` draws a disc in its two colours. So this needs real pictures of
the models for both states. The hand slots already show a creature's model in a small tile
(`HandController`); look there first.

**Keep:** the biome pages and their bars, the page reward, the count, the gold star for an
owned Golden and the ice-blue diamond for an owned Diamond. The four hidden creatures keep
their own page and follow the same rule. The Creatures panel uses the same `portrait()`, so
decide whether it gets the real picture too, and say which you did.

**Check:** silhouettes are readable at tile size on a phone, creatures of very different
shapes are framed sensibly, and opening the Index doesn't stall with 64 models (build them
once, or a page at a time).

## When you report

For each piece: what changed, what you tested in a play test and what you saw, what you
couldn't verify, and any decision left for the developer. Look at the result yourself and fix
what you see before reporting. Update `CLAUDE.md` and `docs/Implementations.md` for anything
that changes a rule (pieces 1 and 1b do; both are already written up there as decided,
not built, so change them to built).
