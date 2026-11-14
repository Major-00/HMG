--!strict
-- Types: the player save shape. When it changes, bump Migrations.CURRENT_VERSION,
-- add a migration step, and update server/Data/Template.

-- One caught orb, still closed. It holds a rarity; which creature it is gets decided when it
-- opens at the Reveal Cloud (CreatureService), so nothing a client can read gives it away.
export type Orb = {
	id: number,
	rarity: string, -- Config/Rarities id
	rank: number, -- 1 (Common) to 6 (Mythic)
	biomeIndex: number, -- where it was caught
	caughtAt: number, -- os.time()
	odds: number?, -- how lucky the catch was: the X of "1 in X" (not set for an everyday one)
	pity: boolean?, -- the Mythic pity gave it: it opens as a Mythic you don't own yet
}

-- A creature that came out of an orb (Nov 7). It lives in your home once you place it (x and
-- z on the floor, in studs); until then x is nil.
export type Creature = {
	id: number, -- the orb's id it came from
	species: string, -- Config/Creatures id
	golden: boolean?, -- the fused version: the same creature in gold, earning Cash.GOLDEN times
	diamond: boolean?, -- the layer above Golden (Nov 11): the same creature in diamond, earning Cash.DIAMOND times.
	--                    Only Common and Uncommon creatures have either (Creatures.hasLayers)
	locked: boolean?, -- can't be sold or fused until unlocked
	rarity: string,
	rank: number,
	biomeIndex: number,
	x: number?,
	z: number?,
}

export type PlayerData = {
	version: number,

	power: number,
	highestBiome: number, -- furthest biome index reached
	pitcher: string, -- active Pitcher id ("fungo"; server/Pitchers)
	trainLevel: number, -- training Altitude step (each one gave Power; Formulas.altitude)
	trainXp: number, -- Lift toward the next Altitude step
	-- Caught orbs not opened yet, oldest first (the field keeps the retired Orbag's name, so no
	-- save migration). With the creatures not placed yet they fill your hand slots
	-- (Formulas.handCount, handCap). Opened at the Reveal Cloud. Each has its own id (nextOrbId counts up and is never reused).
	orbag: { Orb },
	nextOrbId: number,
	creatures: { Creature }, -- opened at the Reveal Cloud; placed ones live in your home
	-- Upgrade tiers (Nov 9; Tuning.Launchers, Orbs, Rings, HomeTiers). 1 is the starting tier.
	launcher: number,
	orb: number,
	ring: number,
	homeTier: number,
	stardust: number, -- the currency for looks; paid by opening orbs
	-- The Index: how many of each creature you've ever revealed, by Config/Creatures id (a Golden
	-- under "<id>:golden"). It only ever grows: selling or fusing never takes an entry away.
	index: { [string]: number },
	week: { key: string, best: number }, -- this week's longest lob, for the weekly board (LeaderboardService)
	funnel: { [string]: boolean }, -- first-session funnel steps already sent to analytics (FunnelService)
	tips: { [string]: boolean }, -- first-session tips already shown (shared/Tips), so each shows once
	mythicDry: number, -- catches since the last Mythic (Catch.MYTHIC_PITY)
	cash: number, -- Cash in hand (Nov 7)
	homeCash: number, -- Cash your creatures earned that waits at your home's Collect pad

	-- Player preferences
	settings: {
		music: boolean,
		sfx: boolean,
		lowGraphics: boolean,
		volume: number, -- sound level, 0 (silent) to 5
		hideOthers: boolean, -- don't draw other players' creatures (off by default)
	},

	-- Lifetime stats (never reset)
	lifetime: {
		swings: number,
		bestDistance: number,
		catches: number, -- creatures caught, ever (the first catch is guaranteed)
		cashEarned: number, -- all Cash collected, ever
		homeCashEarned: number,
		luckiest: number, -- the luckiest catch ever: the X of its "1 in X" -- Cash your creatures earned, ever (until it's above 0, lobs pay Cash)
	},

	firstJoin: number, -- os.time()
	lastJoin: number,
	lastOnline: number, -- os.time() at the last save or leave
}

return {}
