--!strict
-- Assets: every uploaded asset the game uses, by key, in one place. The developer uploads each
-- file to the team's Roblox group and writes its id here (loop/IMPORT_QUEUE.md lists them).
-- An id of 0 means "not uploaded yet", and the game must run with every id at 0: a sound stays
-- silent, an image stays empty, a sky stays the default. Nothing ever waits on an upload.
--   Assets.id("Sfx.Chime")   -> "rbxassetid://9116394545", or "" while the id is 0
--   Assets.has("Sfx.Chime")  -> false while the id is 0

local Assets = {}

local IDS: { [string]: number } = {
	-- Sound (client/Modules/Sfx). Stock Roblox sounds until the sound pass replaces them.
	["Sfx.Chime"] = 9116394545, -- a bright two-note sparkle
	["Sfx.Zoom"] = 9125648149, -- a shimmer
	["Sfx.Streak"] = 9120704978, -- the orb streaking home
	["Sfx.Smack"] = 9113574998, -- a soft catch
	["Sfx.Charge"] = 9116395424, -- a rising shimmer, looped
	["Sfx.Crack"] = 9116395089, -- a short bright hit
	["Sfx.Whoosh"] = 9126228631, -- a magical release

	-- Sound made for the game (ForgeGUI, Nov 10; files in assets/forge/sfx). 0 until uploaded to
	-- the group: each then plays in place of the stock sound or the silence it replaces.
	["Sfx.Lob.Contact"] = 0, -- LobContact.mp3: the bat on the orb
	["Sfx.Lob.Whoosh"] = 0, -- LobWhoosh.mp3: the swing
	["Sfx.Lob.Boom"] = 0, -- LobBoom.mp3: under the big swing tiers
	["Sfx.Orb.Flight"] = 0, -- OrbFlight.mp3: the orb in the air (loop)
	["Sfx.Orb.Land"] = 0, -- OrbLand.mp3: a landing
	["Sfx.Biome.Cross"] = 0, -- BiomeCross.mp3: the orb crosses into a biome
	["Sfx.Catch.Ambience"] = 0, -- CatchAmbience.mp3: the catch POV's hush (loop)
	["Sfx.Catch.Flash"] = 0, -- CatchFlash.mp3: the bang into its eyes
	["Sfx.Return.Zip"] = 0, -- ReturnZip.mp3: the orb streaking back to your hand
	["Sfx.Return.Catch"] = 0, -- ReturnCatch.mp3: the orb landing in your hand
	["Sfx.Reveal.Charge"] = 0, -- RevealCharge.mp3: the charge over the cloud (loop)
	["Sfx.Reveal.Crack"] = 0, -- RevealCrack.mp3: the orb cracks
	["Sfx.Reveal.Pop"] = 0, -- RevealPop.mp3: the creature pops out
	["Sfx.Reveal.Sting"] = 0, -- RevealSting.mp3: NEW CREATURE!
	["Sfx.Home.Place"] = 0, -- HomePlace.mp3: a creature set down at home
	["Sfx.Cash.Collect"] = 0, -- CashCollect.mp3: the Collect pad
	["Sfx.Shop.Buy"] = 0, -- ShopBuy.mp3: an upgrade bought
	["Sfx.Ui.Toast"] = 0, -- UiToast.mp3
	["Sfx.Ui.Open"] = 0, -- UiOpen.mp3: a menu opens
	["Sfx.Ui.Close"] = 0, -- UiClose.mp3: a menu closes
	["Sfx.Ui.Click"] = 0, -- UiClick.mp3: a button
	["Sfx.Ring.Pop"] = 0, -- RingPop.mp3: a Lob Ring hit pops
	["Sfx.Hands.Full"] = 0, -- HandsFull.mp3: hands full

	-- HUD art
	-- The four side buttons, second pass (Nov 10): one quiet set, an off-white line icon each, on
	-- the HUD's own navy tile. Until they're uploaded the tiles show their names.
	["Ui.Button.Index2"] = 0,
	["Ui.Button.Shop2"] = 0,
	["Ui.Button.Creatures2"] = 0,
	["Ui.Button.Settings2"] = 0,
	-- The first pass's art (the bright book and feather, the red basket): not used by the HUD now.
	["Ui.Button.Index"] = 135272662806870, -- the book
	["Ui.Button.Creatures"] = 120374136506592, -- the feather
	["Ui.Button.Shop"] = 0, -- the red basket
	["Ui.Icon.Power"] = 0,
	["Ui.Icon.Stardust"] = 0, -- one soft gold star with two small ones
	["Ui.Icon.Cash"] = 0,
}

function Assets.has(key: string): boolean
	local id = IDS[key]
	if id == nil then
		warn(`[Assets] unknown key "{key}"`)
		return false
	end
	return id ~= 0
end

function Assets.id(key: string): string
	return if Assets.has(key) then `rbxassetid://{IDS[key]}` else ""
end

return Assets
