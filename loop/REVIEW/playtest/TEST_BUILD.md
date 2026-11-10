# The playtest build: notes for the developer

Written Nov 10 by the build loop. It describes the build as it stands in the repo and in Studio; nothing here has been published.

## What's in

A new player can go through the whole core loop with no script errors:

1. **Spawn** on the launch pad (at your home once it holds a creature).
2. **Lob**: tap anywhere on the pad. Every tap hits. +1 Lob Power a lob.
3. **Catch**: guaranteed on lob 2, then 25% a lob with a pity after 7 dry lobs. The catch plays as the POV scene; the orb returns to a hand slot (3 slots).
4. **Reveal**: on the Reveal Cloud the Open Orb button opens one orb a press. The build-up grows with rarity up to the Mythic's night sky.
5. **Place**: the creature comes to your hand slot; walk into your home and tap to place it. It moves by its type and earns Cash each second; step on the Collect pad to collect.
6. **Upgrade**: launchers and orbs in the Shop (the button, or the blue stall), Lob Rings at your home's stand, home slots inside your home.
7. **Lob farther**: reach is Lob Power times the launcher; each biome needs more reach.

Also in: the Lob Rings (training), the HUD, toasts, the Creatures menu (Sell, Lock), the Index, six first-session tips, the leaderboard wall, funnel analytics, saves (version 5).

## What's a stand-in

| Thing | What testers see | The real thing |
| --- | --- | --- |
| Every creature | A simple blocky bird in the creature's own two colours, at its real size | The Meshy models, one by one. The griffin is ready and waits for one import |
| The signature pose (Epic up) | Reared up with wings spread | Each creature's own animation |
| Stat icons, the Shop button | Words ("Lob Power", "Stardust") and a plain tile | Icon art, after the UI-look review |
| Index cards | Names on the creature's colours, or "???" | Silhouettes of the models |
| Sound | The stock sounds from before | 23 new sounds, once uploaded |
| Skies | The hub's sky everywhere | A painted sky per biome |

## Not in this build

Fusing and Goldens, the trail shelf and what Stardust buys, lob abilities, passes and anything sold for Robux, limited pets, the sky event, music, a settings menu, Most Creatures and Top Cash.

## What to tell testers

- Tap anywhere on the yellow launch pad to lob. There is no button.
- Your orb doesn't say who caught it: open it on the white cloud in the middle.
- Walk into your own fenced home to place a creature.
- Nothing can be lost, and nobody can take anything.

## What to watch

The first-session targets, which the funnel events also record (Creator Hub, Analytics, Funnels):

| Target | How to see it |
| --- | --- |
| First lob under 10 seconds | Do they tap at once, or look for a button? |
| First catch and first reveal under 60 seconds | Do they find the Reveal Cloud after the tip? Do they press Open Orb? |
| First creature placed under 3 minutes | Do they find their own home? Do they understand "tap to place"? |

Also worth watching: whether anyone finds the Lob Rings without being told; whether the Shop toast gets pressed; whether the slow ring speed ("Lob farther to train at full speed") reads as a hint or as a bug; how long before the first launcher is bought (the Math model says a few minutes).

## Performance, as measured

On the build machine (a desktop, in Studio; not a phone):

| Scene | Script time a frame (Heartbeat) |
| --- | --- |
| Hub with empty homes | 0.53 ms |
| Five full homes, 75 moving stand-in creatures | 1.40 ms |

So 75 creatures cost about 0.9 ms a frame here. A low-end phone is several times slower, so expect a few milliseconds there: inside a 16.6 ms frame, but worth measuring on a real device. The stand-ins are the worst case (13 parts each); a real model is one skinned mesh.

What already keeps it light: creatures farther than 90 studs from the camera move about 7 times a second, not every frame, and only near ones flap; nothing on the server runs every frame except one early-exit check; the Lob Rings draw only while someone trains; the flight readout updates 10 times a second and only during a lob.

**Not measured:** frame rate and memory on a phone, five real players at once, and the MicroProfiler. Frame rate could not be read from Studio while its window was in the background. These need a published test build on real devices.

## Known issues

- One asset fails to load on every start (`rbxassetid://203785492`, "Asset type does not match requested type"). It predates the loop and has not been traced.
- The leaderboard wall's text is small from the middle of the hub.
- The retired pitching-machine code is still in the repo (never reached).
- A sixth player in a server gets no home (the place's max players must be 5).
