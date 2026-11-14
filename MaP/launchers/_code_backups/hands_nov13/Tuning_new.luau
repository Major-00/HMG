--!strict
-- Tuning: every tunable number in the game lives here. Code reads these; it never hard-codes them.
-- Distances are in studs along the flight track, measured from the hit line.

local Tuning = {
	Data = {
		AUTOSAVE_SECONDS = 120, -- how often each save is written while playing (ProfileStore default is 300)
		LOAD_TIMEOUT = 30, -- seconds GetData waits for a save to load before giving up
		-- Seconds before a player whose save won't load is kicked. Keep above ~45s: ProfileStore
		-- waits that long to take a save over from a server that crashed.
		LOAD_KICK_SECONDS = 60,
	},

	Pitch = {
		-- The pitcher every player starts with (a module of this id in server/Pitchers). Fungo is
		-- a one-tap self-toss; the pitching machine is kept as a second slot implementation.
		DEFAULT_PITCHER = "fungo",
		-- Fungo: a toss may reach the server this much before its cycle is over (the client times
		-- the cycle from its own tap, so network jitter can make it a little early). Spam
		-- protection still allows one hit per cycle.
		TOSS_GRACE = 0.3,
		-- A valid toss that still comes too early (a slow swing before it, then a fast one) is
		-- held on the server until its cycle opens, if that's at most this many seconds away,
		-- rather than refused. One held toss at a time, so it's still one hit per cycle.
		TOSS_MAX_HOLD = 1.5,

		-- Pitching machine (not used by default)
		MACHINE_TRAVEL_TIME = 0.7, -- seconds from release to the plate
		MACHINE_COOLDOWN = 0.5, -- seconds after a hit (or a miss) before the next release
		FIRST_PITCH_DELAY = 0.5, -- seconds after the character spawns before the first pitch
		LATE_WINDOW = 1.0, -- a tap still hits until this long after the ball reaches the plate
		SERVER_GRACE = 1.0, -- the server keeps the pitch open this much longer for slow connections
	},

	Power = {
		PER_HIT = 1, -- the "+1": Power gained per hit, before multipliers
	},

	-- Distance comes from reach (the Math model's Nov 9 retune; it replaced the straight line that
	-- crossed the whole lane by Power 182). reach = Power x the launcher's multiplier. BIOMES[i] is
	-- the reach that lands exactly at biome i's start (BiomeStarts), CLIFF the reach that lands at
	-- the closing cliff (LANE_END); between two of them the distance runs in a straight line
	-- (Formulas.distance). Reach 8, eight lobs, lands in the Windy Highlands.
	-- Nov 13 (launchers are looks, decided Nov 12): reach is Power alone, so the lane was rescaled to
	-- Power to keep every biome's hour; the closing cliff comes with the top swing tier.
	Reach = {
		BIOMES = { 0, 8, 60, 370, 4000, 13500 },
		CLIFF = 36000,
	},

	-- Where each biome starts, in studs from the hit line, in Config/Biomes order: each one is that
	-- biome's floor edge on the island map (Meadow, Windy Highlands, Tundra, Jungle Ruins,
	-- Coral Reef, Geyser Flats) less the hit line's Z (World.HIT_ZONE.front, 16.5 since the Nov 6
	-- hub). The map is built at 1.25x the Blender layout (MaP/EXPORT_SPEC.md); the lane ends at the
	-- Geyser Flats' closing cliff behind the giant geyser, about 2,277 studs past the hit line.
	BiomeStarts = { 0, 190, 440, 752, 1127, 1596 },
	LANE_END = 2277, -- the closing cliff: no lob lands past it

	-- The four upgrade ladders (Nov 9), bought with Cash, one job each. Tier 1 is what everyone
	-- starts with; any tier you can afford can be bought, skipping the ones between (the price is
	-- that tier's own). First-pass numbers from the Math model.
	--   Launchers  distance: the multiplier on reach. Bought at the blue stall.
	--   Orbs       Luck: the multiplier on Luck. Bought at the blue stall.
	--   Rings      Lob Power a hit at your home's Lob Rings. Bought at the rings.
	--   Homes      creature slots. Bought at your home.
	Launchers = {
		-- Looks only (Nov 12, built Nov 13): a launcher changes what you hold and how the lob looks,
		-- never how far it goes. Prices: today's ladder kept as it was, and Starcore added on top
		-- (a placeholder, 2.5x the one before) so all eight launchers have a tier; tune freely.
		{ name = "Spikeheart", cost = 0 }, -- names: the launchers on these tiers (LauncherLook.KEYS, Nov 13)
		{ name = "Bloombat", cost = 300 },
		{ name = "Curseblade", cost = 7000 },
		{ name = "Icespire", cost = 84000 },
		{ name = "Tidepike", cost = 2400000 },
		{ name = "Emberclub", cost = 7600000 },
		{ name = "Stormclub", cost = 16000000 },
		{ name = "Starcore", cost = 40000000 },
	},
	Orbs = {
		{ name = "Plain Orb", luck = 1, cost = 0 },
		{ name = "Bright Orb", luck = 1.15, cost = 2500 },
		{ name = "Lucky Orb", luck = 1.3, cost = 60000 },
		{ name = "Charmed Orb", luck = 1.5, cost = 470000 },
		{ name = "Wonder Orb", luck = 1.75, cost = 4000000 },
		{ name = "Star Orb", luck = 2, cost = 11000000 },
	},
	Rings = {
		{ name = "Leafy Ring", power = 1, cost = 0 },
		-- costs Nov 12 (built Nov 13): the launchers' old prices moved onto the rings, so Cash keeps its weight
		{ name = "Fluffy Ring", power = 2, cost = 9500 },
		{ name = "Splashy Ring", power = 3, cost = 122000 },
		{ name = "Whirly Ring", power = 5, cost = 2700000 },
		{ name = "Sparkly Ring", power = 8, cost = 11000000 },
		{ name = "Starry Ring", power = 13, cost = 29000000 },
	},
	HomeTiers = {
		{ slots = 10, cost = 0 },
		{ slots = 11, cost = 10000 },
		{ slots = 12, cost = 150000 },
		{ slots = 13, cost = 2400000 },
		{ slots = 14, cost = 7000000 },
		{ slots = 15, cost = 14000000 },
	},

	-- Stardust, the currency for looks (Nov 8): every orb opened at the Reveal Cloud pays some,
	-- more the rarer the creature (by rank, Common to Mythic).
	Stardust = {
		PER_ORB = { 2, 5, 15, 40, 120, 400 },
	},

	World = {
		-- The hub's launch zone fills the lane mouth (x = +-38, z = 3 to 16.5, Nov 6 hub). Its front
		-- edge is the hit line (Z = 16.5) and the lane runs down +Z. Each player's lane is also their
		-- home: they spawn at the map's HomeSpawn_<lane> marker, and its owner label shows their name.
		LANE_COUNT = 5, -- batting lanes and homes per server (one each; set the place's max players to match)
		LANE_SPACING = 15.2, -- studs between lanes, side to side (5 x 15.2 = the 76-stud launch zone)
		-- How fast players run (Nov 7, Roblox's default is 16). Roblox speeds its run animation
		-- up with it, so the feet keep up. Try 20 to 24 in a play test.
		WALK_SPEED = 22,
		PITCH_DISTANCE = 20, -- studs from the plate to the pitching machine (when it's used)
		STRIKE_HEIGHT = 3, -- studs above the ground where the ball is hit
		-- The shared hitting zone (shared/HitZone): the launch strip across every lane, from `back`
		-- (the back of the launch strip) up to the hit line at `front`. Taps throw only from here
		-- (PAD_MARGIN); the ball starts at the bat's point, kept inside the zone. Its width comes
		-- from LANE_COUNT and LANE_SPACING. Distances are measured from the hit line (Z = front).
		HIT_ZONE = { back = 3, front = 16.5 }, -- the hub's launch zone (13.5 studs deep)
		-- Throwing is only from the launch pad: a tap counts when the batter stands in the zone or
		-- within this many studs of its edge (a forgiving border); elsewhere it shows a hint.
		PAD_MARGIN = 2,
	},

	-- The Lob Rings at each home (Nov 9; LobRingService): training with the game's own motion.
	-- Stand on your home's spot (in front of your fence) and the ring serves you: an orb forms on
	-- the ring, rides around it, flies to hang in front of you, you swing on your own and lob it
	-- back through the middle, where it pops ("+N Lob Power"). No buttons; walk or jump away to
	-- stop. One hit every BEAT seconds at every tier; the ring's tier (Tuning.Rings) sets the Lob
	-- Power a hit. Hits at home never catch, so past the end of your farthest biome (Formulas.
	-- ringSlow) the rings run at SLOW speed: lobbing farther is what lifts that. Now and then the
	-- ring glows; a tap on it doubles your next GLOW_HITS hits. Missing it costs nothing.
	RingTraining = {
		BEAT = 2, -- seconds a hit, at every tier (30 a minute)
		SLOW = 0.25, -- past your farthest biome: this share of the speed (a hit every BEAT / SLOW)
		-- The beat's choreography, seconds from its start (visual; the hit lands at POP):
		RIDE = 0.45, -- the orb forms at the top of the ring and rides round to the bottom ...
		SERVE = 0.9, -- ... flies to the spot in front of you ...
		HANG = 1.1, -- ... hangs there for a beat ...
		CONTACT = 1.2, -- ... the swing meets it ...
		POP = 1.5, -- ... and it pops in the middle of the ring: the hit
		GLOW_EVERY = { 20, 35 }, -- seconds between glows, random in this range
		GLOW_WAIT = 6, -- seconds the ring stays glowing, waiting for a tap
		GLOW_HITS = 5, -- hits a tapped glow doubles
		-- Where each home's stand and ring are (map markers LobStand_<n> and LobRing_<n>,
		-- MaP/tools/lobrings.py): the stand is STAND_X from the home's left edge (Homes.FIRST_X +
		-- (n - 1) x Homes.STEP) at z = STAND_Z; you face +X; the ring stands RING_AHEAD farther along
		-- +X at z = RING_Z, its centre CENTRE_Y up.
		STAND_X = 40,
		STAND_Z = -93.75,
		RING_AHEAD = 16,
		RING_Z = -92.5,
		CENTRE_Y = 4.5,
		RING_RADIUS = 3.4, -- the hoop's radius, where the orb rides
		ZONE = 3.5, -- studs from the stand that count as standing on it
	},

	-- Client-only visuals (no effect on stats)
	Flight = {
		MIN_TIME = 0.8, -- seconds in the air for the shortest hit
		MAX_TIME = 3.5, -- seconds in the air for the longest hit
		SECONDS_PER_STUD = 0.004, -- added air time per stud of distance
		-- Lowered Nov 6 (from 0.25 and 250) so the lane stays in view under a long hit.
		ARC_HEIGHT_RATIO = 0.125, -- arc peak = distance * ratio ...
		MAX_ARC_HEIGHT = 80, -- ... up to this many studs (so the walls frame the flight; the Nov 5 proposal)
		-- Seconds the ball stays on the ground after landing. Longer than the longest catch reveal
		-- (Reveal.FULL), so the ball is there for the whole reveal and the camera can still read
		-- the flight's final distance when it heads back.
		LINGER_TIME = 13, -- (the POV catch now runs up to about 11s for a Mythic: Reveal.LOOK)
		TRAIL_LIFETIME = 0.2, -- seconds a trail segment lasts (short = cheap)
		MAX_BALLS = 6, -- most balls drawn at once per player
	},

	-- Ball-cam. The server also uses these (Formulas.ballCamTime) to hold the next pitch until
	-- the camera is back, so every hit can be watched.
	Camera = {
		BACK = 14, -- studs behind the ball
		UP = 5, -- studs above the ball
		LOOK_AHEAD = 10, -- camera looks this far past the ball
		MIN_CLEARANCE = 6, -- camera never goes lower than this above the ground
		FOLLOW_SHARPNESS = 12, -- higher = camera sticks closer to the ball
		SLOWMO_PORTION = 0.25, -- the last quarter of the final descent ...
		SLOWMO_SPEED = 0.4, -- ... plays at 40% speed
		-- (The camera stays on the landing for the catch reveal: Tuning.Reveal.)
		RETURN_TIME = 0.35, -- seconds to swoop back to the batter
		CUT_BEYOND = 250, -- landings farther than this cut back (fade) instead of swooping
		CUT_TIME = 0.3, -- seconds for the fade-out + fade-in of a cut
		PITCH_ARRIVE_AFTER_RETURN = 0.15, -- machine: next ball reaches the plate this long after the camera is back
	},

	Swing = {
		TO_CONTACT = 0.07, -- seconds from the ready pose to the strike point
		FOLLOW_THROUGH = 0.09, -- seconds sweeping across after contact
		RECOVER = 0.22, -- seconds back to the ready pose
	},

	-- Fungo hitting: one tap = toss and swing in one motion. Every tap hits; distance comes from
	-- stats only. The server times the next toss from the same numbers (Formulas.ballCamTime).
	Fungo = {
		-- Seconds from the tap to the ball leaving the bat (after any hit-stop): the toss goes up,
		-- the batter sets into the stance while it's in the air, loads and swings as it comes
		-- down. The server times each cycle from this too (Pitchers/Fungo).
		CONTACT_AT = 0.45,
		-- At contact the camera stays on the batter this long (the swoosh and the follow-through
		-- are seen), then glides onto the ball over CAMERA_GLIDE seconds. Both run inside the
		-- ball's flight, so they never change the pacing.
		CAMERA_BEAT = 0.25,
		CAMERA_GLIDE = 0.3,

		-- The batter's animations (client/Modules/SwingAnimator). Paste each published id here as
		-- "rbxassetid://<number>". Empty: in Studio the KeyframeSequence of the same name in
		-- assets/Animations plays instead (tools/animations/generate.py makes them); in a live
		-- server the simple swing plays. swings[i] is Power tier i (TIERS below); upperSwings[i]
		-- is its upper-body version, played while walking (empty: the full-body swing plays).
		ANIMATIONS = {
			stance = "rbxassetid://111703980594093", -- FungoStance (re-published Nov 6)
			carry = "rbxassetid://115077687678563", -- FungoCarry (Nov 6: free arm left to the walk)
			draw = "rbxassetid://72703851427161", -- FungoDraw (Nov 7: the bat off the back on the launch pad)
			stow = "rbxassetid://102418956800797", -- FungoStow (Nov 7: and back onto the back off it)
			orbHold = "", -- OrbHold (Nov 7: the glove arm raised for the orb; publish and paste)
			orbCatch = "", -- OrbCatch (Nov 7: the raised hand gives as the orb lands; publish and paste)
			cheer = "", -- Cheer (Nov 7: both fists up for a new creature; publish and paste)
			swings = {
				"rbxassetid://137960444721090", -- FungoSwingPop (re-published Nov 6)
				"rbxassetid://101496429475096", -- FungoSwingSolid
				"rbxassetid://127672383661264", -- FungoSwingCrush
				"rbxassetid://87208833651535", -- FungoSwingBlast
				"rbxassetid://139309452484135", -- FungoSwingLaunch
			},
			upperSwings = { -- played while walking (first published Nov 6)
				"rbxassetid://74356426217660", -- FungoSwingUpperPop
				"rbxassetid://96330319312645", -- FungoSwingUpperSolid
				"rbxassetid://111521129573390", -- FungoSwingUpperCrush
				"rbxassetid://122111165726113", -- FungoSwingUpperBlast
				"rbxassetid://126481818315782", -- FungoSwingUpperLaunch
			},
		},
		CYCLE = 0.8, -- seconds from the tap to the end of the swing; the same at every tier
		STRIKE_FORWARD = 2.5, -- studs in front of the batter where the ball is hit
		STRIKE_SIDE = 0.8, -- ... and this far to the batter's right

		-- The swing grows with Power, visual and audio only (CLAUDE.md guardrail 4): it never
		-- changes the result or the cycle time. A tier applies from its minPower up.
		--   tossHeight  studs the ball goes above the strike point (a higher toss just moves
		--               faster: the time is fixed)
		--   hitStop     seconds the bat and ball freeze at contact (taken from the toss, so the
		--               ball still launches at CONTACT_AT)
		--   punch       degrees the camera's field of view kicks in at contact
		--   crackVolume / crackPitch  the bat-crack sound
		--   sparks      impact particles; dust: ground dust ("lift-off"); 0 = none
		--   shockwave   ground ring { size = studs across at its widest, time = seconds }, or nil
		--   trailWidth  how much wider the ball's trail is than the base
		--   swoosh      the bat's white swing arc { lifetime = seconds it lingers, width = studs }
		TIERS = {
			{
				minPower = 0,
				name = "pop",
				tossHeight = 5,
				hitStop = 0,
				punch = 0,
				crackVolume = 0.35,
				crackPitch = 1.25,
				sparks = 0,
				dust = 0,
				shockwave = nil,
				trailWidth = 1,
				swoosh = { lifetime = 0.1, width = 1.2 },
			},
			{
				minPower = 50,
				name = "solid",
				tossHeight = 5.5,
				hitStop = 0.02,
				punch = 2,
				crackVolume = 0.5,
				crackPitch = 1.1,
				sparks = 6,
				dust = 0,
				shockwave = nil,
				trailWidth = 1.2,
				swoosh = { lifetime = 0.12, width = 1.6 },
			},
			{
				minPower = 500,
				name = "crush",
				tossHeight = 6,
				hitStop = 0.035,
				punch = 4,
				crackVolume = 0.7,
				crackPitch = 1,
				sparks = 12,
				dust = 6,
				shockwave = nil,
				trailWidth = 1.5,
				swoosh = { lifetime = 0.14, width = 2 },
			},
			{
				minPower = 5000,
				name = "blast",
				tossHeight = 6.5,
				hitStop = 0.05,
				punch = 6,
				crackVolume = 0.85,
				crackPitch = 0.9,
				sparks = 18,
				dust = 10,
				shockwave = { size = 14, time = 0.35 },
				trailWidth = 2,
				swoosh = { lifetime = 0.17, width = 2.5 },
			},
			{
				minPower = 36000, -- (45,000 before Nov 13: it arrives with the closing cliff)
				name = "launch",
				tossHeight = 7,
				hitStop = 0.06,
				punch = 9,
				crackVolume = 1,
				crackPitch = 0.8,
				sparks = 24,
				dust = 16,
				shockwave = { size = 24, time = 0.45 },
				trailWidth = 2.6,
				swoosh = { lifetime = 0.2, width = 3 },
			},
		},
	},

	-- The landing hold: the camera stays on the landing before swooping back. The server times the
	-- next pitch with the same numbers (Formulas.revealTime / ballCamTime). Visual only: it never
	-- changes the result.
	-- The catch on the final landing (server, CatchService). Every landing catches (Nov 12: the
	-- 25% chance and its pity are gone), except while hands are full and before the first catch.
	Catch = {
		-- Which creature (Nov 12, built Nov 13): this share of orbs opens as one of the creatures of the
		-- biome the orb landed in (of the rarity rolled); the rest as any creature of that rarity
		BIOME_LEAN = 0.5,
		FIRST_ON_HIT = 2, -- a player's first catch is guaranteed on this hit (Context: first or second)
		-- Rarity weights, lowest first (Config/Rarities). Luck multiplies the weights of
		-- LUCKY_FROM and up, so farther hits catch rarer creatures.
		-- Nov 12, built Nov 13 (every lob catches): the landings that used to be empty became Commons
		-- and Uncommons, so Rare and up arrive at about the same hour as before
		WEIGHTS = { 66.5, 27.7, 4, 1.6, 0.2, 0.02 },
		LUCKY_FROM = 3, -- Rare and up
		-- Luck = min(1 + distance x LUCK_PER_STUD, LUCK_CAP) x the orb's Luck (Formulas.luck): x1 on
		-- the launch pad, x8 at the closing cliff.
		LUCK_PER_STUD = 7 / 2277,
		LUCK_CAP = 8,
		-- After this many catches in a row with no Mythic, the next catch is a Mythic, and at the
		-- Reveal Cloud it opens as one you don't own yet (save `mythicDry`).
		MYTHIC_PITY = 1050, -- (700 before every lob caught)
		FULL_FROM = 3, -- rarity rank that plays the full POV (Rare and up); lower ones get the short one
		-- Once a save has caught this many, its Common and Uncommon catches play quick
		-- (Reveal.QUICK): the long look-around earns its time on the rare ones.
		QUICK_AFTER = 5,
	},

	-- Roblox's own prompts (Nov 13): how long each is held before it happens, in seconds. The ring
	-- that fills is the "are you sure" testers asked for; a stall only opens a menu, so it's quick.
	Prompts = {
		OPEN = 0.8, -- open an orb at the Reveal Cloud
		FUSE = 1.0, -- fuse three
		UPGRADE = 0.7, -- a Lob Ring or home upgrade
		STALL = 0.4, -- open the stall's shop
	},

	-- What you carry (Nov 13: Roblox's own Backpack, ToolService; until then our own hand slots).
	-- Slot 1 is your launcher; the other nine carry orbs and creatures, so a full hotbar on a
	-- computer is exactly full (1 to 0). A phone shows what fits; the rest wait in Roblox's
	-- inventory. HELD_MAX: the biggest a creature is drawn in your hand (1.5 times the avatar);
	-- placed at home, it's its real size.
	-- Hand slots (Nov 9; they replace the Orbag): what you carry. A caught orb takes a slot, stays
	-- in it as the creature once opened at the Reveal Cloud, and frees it when the creature is
	-- placed at home or sold. Full, landings stop catching (and pity pauses); the lob is never
	-- blocked. START for everyone; MAX is the most a pass may ever raise it to (what fits on a
	-- phone). Formulas.handCount / handCap.
	Hands = {
		START = 9,
		MAX = 9,
		HELD_MAX = 7.5,
	},

	-- The Index (approved Nov 10): every finished biome page (all of that biome's catchable
	-- creatures revealed at least once) adds this much to the Cash a second of every creature at home.
	Index = {
		PAGE_BONUS = 0.05,
	},

	-- The orb's way back to your hand (Nov 7; the name is from the retired Orbag, kept so the
	-- camera code doesn't change). After the catch view (Nov 7): the signal, a pillar of light in the rarity's colour at the
	-- landing (SIGNAL_TIME), then a cut to the return shot at the batter (RECEIVE_TIME): the
	-- glove hand raised, the orb streaking home into it (STREAK_TIME), a shake there (HOLD_TIME,
	-- harder the rarer), and into a hand slot. Both are part of the cycle the server times
	-- (Formulas.receiveTime); a tap skips them. Placeholders.
	Orbag = {
		SIGNAL_TIME = 0.9,
		SIGNAL_PULL = 0.3, -- (inside SIGNAL_TIME) the camera pulls back over the landing first ...
		BEAM_RISE = 0.25, -- ... then the beam rises ...
		BEAM_HOLD = 0.15, -- ... stands ...
		BEAM_FADE = 0.3, -- ... and fades (into the cut)
		RECEIVE_TIME = 1.3,
		STREAK_TIME = 0.55, -- (inside RECEIVE_TIME) down from the sky into the hand, slowing as it lands
		HOLD_TIME = 0.5, -- (inside RECEIVE_TIME)
	},

	-- Opening orbs (Nov 7): stand on the Reveal Cloud and the orbs in your hand slots open one after
	-- another; each new creature then goes to your home with a tap there. Placeholders.
	RevealCloud = {
		CENTER = Vector3.new(0, 0, -50.5), -- the cloud's middle (the imprint)
		RADIUS = 26, -- studs from the middle that count as standing on it (its lobes reach ~34)
		-- The opening scene's pace (pass 2, Nov 7), by rarity: Common and Uncommon, Rare and Epic,
		-- Legendary and Mythic. hold: the orb up in your hand; float: to the cloud; charge: the
		-- build-up (push-in, shake, sparkles); hitstop: the beat before the crack; shake: how hard
		-- the camera trembles at the end of the charge (studs). The bars stay up until the crack.
		PACE = {
			{ hold = 0.45, float = 0.9, charge = 1.3, hitstop = 0.08, shake = 0.12 },
			{ hold = 0.6, float = 1.1, charge = 2.1, hitstop = 0.14, shake = 0.2 },
			{ hold = 0.8, float = 1.4, charge = 3.2, hitstop = 0.35, shake = 0.32 },
		},
		CARD_TIME = 1.8, -- seconds the "New creature!" card stays (a tap moves on)
		MIN_GAP = 1, -- the server opens at most one orb this often per player
	},

	-- Fusing at the Reveal Cloud (Nov 9, rules Nov 11; Shared/Fusing). The hidden chance rides only
	-- on fuses of plain creatures, by the trio's rank: { creature id, 1 in N }. Starting numbers.
	Fuse = {
		HIDDEN = {
			[1] = { "cloud_puff", 50 },
			[2] = { "cloud_puff", 50 },
			[3] = { "orb_stag", 25 },
			[4] = { "orb_stag", 25 },
			[5] = { "sky_whale", 10 },
		},
		CAPSTONE = { ingredients = { "cloud_puff", "orb_stag", "sky_whale" }, result = "isle_turtle" },
		MIN_GAP = 1, -- the server settles at most one fuse this often per player
	},

	-- The five homes across the back of the hub (map: Hub_B9), one per lane: home n is lane n's.
	Homes = {
		FIRST_X = -186, -- home 1's left edge (x); each next home is STEP further
		STEP = 80,
		WIDTH = 52,
		FRONT_Z = -101, -- every home's front fence (z); they run DEPTH back from it
		DEPTH = 40,
		MARGIN = 3, -- creatures stay this far inside the fence
	},

	-- Cash (Nov 7): every creature in your home earns Cash each second. It piles up at your home
	-- until you step on its Collect pad (the round gold glow behind the fence), and keeps piling
	-- while you're away, for up to OFFLINE_CAP. Until your home has earned its first Cash, each
	-- lob pays STARTER_PER_LOB, so a new player is never stuck at $0. Placeholders (the numbers
	-- suggested in docs/ARCHITECTURE.md, Planned).
	Cash = {
		PER_SECOND = { -- by rarity id (Config/Rarities)
			common = 1,
			uncommon = 3,
			rare = 10,
			epic = 35,
			legendary = 120,
			mythic = 400,
		},
		OFFLINE_CAP = 2 * 60 * 60, -- seconds away that still earn
		STARTER_PER_LOB = 5,
		GOLDEN = 4, -- a Golden earns this many times its plain version
		DIAMOND = 16, -- a Diamond: the layer above Golden (Nov 11). Set Nov 12 by the Math page's layer rule: 4x the one below, a third more than the three Goldens (12x)
		SELL_SECONDS = 120, -- a creature sells for this many seconds of its Cash (docs/ARCHITECTURE.md)
		NO_SELL = { mythic = true }, -- Mythics are never sold
		PAD_BACK = 9, -- the Collect pad's middle: this far behind the home's front fence ...
		PAD_RADIUS = 6, -- ... and this many studs from it counts as standing on it
	},

	Reveal = {
		EMPTY = 1, -- seconds for a landing that can't catch: hands full, or a lob before the first catch
		QUICK = 0.6, -- a quick catch plays in this share of the time (Catch.QUICK_AFTER)
		CATCH = 3, -- seconds for the short POV of a low catch (Common, Uncommon): the same scene, tighter
		FULL = 5.5, -- (old fixed length; the POV catch is now timed by LOOK, Formulas.catchBeats)
		-- The POV catch's pace (Nov 7, slowed: the look-around is the suspense). Seconds; the
		-- PER_RANK ones are added for each rank above Common, so the rarer look around longer.
		LOOK = {
			FLY = 0.9, -- the flight down (short POV: Common, Uncommon) ...
			FLY_FULL = 1.6, -- ... and the full one (Rare and up, a first catch)
			LOOK1 = 0.6, PER_RANK1 = 0.3, -- the first look away
			PAUSE = 0.3, PER_RANK_PAUSE = 0.08, -- a still pause
			LOOK2 = 0.5, PER_RANK2 = 0.25, -- the second look, sweeping toward it
			SIZE_UP = 0.35, PER_RANK_SIZE = 0.08, -- it spots the orb and sizes it up
			STEPS = 3, -- steps toward it (+1 every second rank)
			STEP_TIME = 0.32, -- seconds a step
			AFTER = 1.35, -- the bang, the white-out, and the lit orb
		},
		-- Tapping skips the hold and tells the server (Ready) so the next pitch comes sooner.
		-- The server never throws it earlier than this long after the ball lands (plus the
		-- camera's return), so skipping can't make the game faster than this.
		MIN_SHOWN = 0.3,
	},
}

return Tuning
