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

	-- UI pictures, the bold look (Nov 10, W16; files in assets/ui_final). The frames, bars and
	-- buttons are drawn by the game; only these pictures are uploaded. Uploaded Nov 10.
	["Ui.Button.Index3"] = 85505858868828, -- Index.png: the blue book
	["Ui.Button.Shop3"] = 85922423398915, -- Shop.png: the red basket
	["Ui.Button.Creatures3"] = 92698925842427, -- Creatures.png: the wing
	["Ui.Button.Settings3"] = 85147776107835, -- Settings.png: the gear
	["Ui.Icon.Power2"] = 121310333266436, -- Power.png
	["Ui.Icon.Stardust2"] = 87007093397768, -- Stardust.png
	["Ui.Icon.Cash2"] = 110889314527263, -- Cash.png
	["Ui.Icon.Lock"] = 107472710293908, -- Lock.png: the gold padlock, shut
	["Ui.Icon.Unlock"] = 133198010389189, -- Unlock.png: the grey padlock, open
	["Ui.Icon.Volume"] = 108755335117515, -- Volume.png: the speaker
	["Ui.Icon.Music"] = 125874014431493, -- Music.png: the note
	-- The Robux shop's item pictures (Config/Products). 0 until uploaded: the card shows no picture.
	["Ui.Shop.PassCash"] = 114033616879512, -- PassCash.png
	["Ui.Shop.PassLuck"] = 135020497247121, -- PassLuck.png
	["Ui.Shop.PassAuto"] = 0, -- PassAuto.png
	["Ui.Shop.Cash1"] = 95564654251811, -- Cash1.png: a stack
	["Ui.Shop.Cash2"] = 140044621383162, -- Cash2.png
	["Ui.Shop.Cash3"] = 104713968040155, -- Cash3.png
	["Ui.Shop.Cash4"] = 82830233357713, -- Cash4.png: a safe
	["Ui.Shop.Dust1"] = 127334203941026, -- Dust1.png: a handful
	["Ui.Shop.Dust2"] = 121193439036308, -- Dust2.png
	["Ui.Shop.Dust3"] = 99682326223787, -- Dust3.png: a chest
	-- The Index's biome pictures, one little island each. 0 until uploaded: the biome's emoji
	-- stands in ("?" for the hidden page).
	["Ui.Biome.meadow"] = 103040890476681, -- BiomeMeadow.png
	["Ui.Biome.windy_highlands"] = 106964274082094, -- BiomeHighlands.png
	["Ui.Biome.tundra"] = 107418801156367, -- BiomeTundra.png
	["Ui.Biome.jungle_ruins"] = 100734621745030, -- BiomeJungle.png
	["Ui.Biome.coral_reef"] = 135253262614607, -- BiomeCoral.png
	["Ui.Biome.geyser_flats"] = 112018375375741, -- BiomeGeyser.png
	["Ui.Biome.hidden"] = 101335650714478, -- BiomeHidden.png: the black island with a question mark
	-- The blue stall's orbs, one per tier (Tuning.Orbs): a plain sphere of one colour each.
	-- 0 until uploaded: the row shows no picture.
	["Ui.Orb.1"] = 89029245650149, -- Orb1.png: Plain, pearl
	["Ui.Orb.2"] = 133943877215279, -- Orb2.png: Bright, blue
	["Ui.Orb.3"] = 92756688936457, -- Orb3.png: Lucky, green
	["Ui.Orb.4"] = 135914865268368, -- Orb4.png: Charmed, purple
	["Ui.Orb.5"] = 91903828651068, -- Orb5.png: Wonder, gold
	["Ui.Orb.6"] = 92850756226577, -- Orb6.png: Star, pink
	-- Earlier passes' art, no longer used by the game.
	["Ui.Button.Index2"] = 0,
	["Ui.Button.Shop2"] = 0,
	["Ui.Button.Creatures2"] = 0,
	["Ui.Button.Settings2"] = 0,
	["Ui.Button.Index"] = 135272662806870, -- the book
	["Ui.Button.Creatures"] = 120374136506592, -- the feather
	["Ui.Button.Shop"] = 0, -- the red basket
	["Ui.Icon.Power"] = 0,
	-- the hotbar's orbs (Nov 13, ToolService): an orb in each rarity's colour, rendered in Blender
	-- (MaP/creatures/export/OrbIcon<rank>.png)
	["Ui.OrbIcon.1"] = 108406249471292,
	["Ui.OrbIcon.2"] = 91620069283760,
	["Ui.OrbIcon.3"] = 115182869679599,
	["Ui.OrbIcon.4"] = 71178591863090,
	["Ui.OrbIcon.5"] = 119405947365533,
	["Ui.OrbIcon.6"] = 106799180132967,
	["Ui.Icon.Stardust"] = 0,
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

-- An image id for anything that takes one (a Tool's TextureId as well as an ImageLabel).
function Assets.image(key: string): string
	return Assets.id(key)
end

function Assets.id(key: string): string
	return if Assets.has(key) then `rbxassetid://{IDS[key]}` else ""
end

return Assets
