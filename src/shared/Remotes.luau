--!strict
-- Remotes: every client<->server message, by name. The server creates them all at
-- startup under ReplicatedStorage.Remotes (CreateAll); the client waits for them.
-- The server validates every argument. The client never sends stat values.
-- Payload types are in HookTypes.

local ReplicatedStorage = game:GetService("ReplicatedStorage")
local RunService = game:GetService("RunService")

local Remotes = {}

-- Client -> Server (RemoteEvent)
Remotes.Events = {
	"Swing", -- (id: number) a Fungo toss id or the machine's pitch id. One hit per cycle; repeats are ignored.
	"Ready", -- (hitId: number). The landing hold for that hit was skipped; the next pitch may come sooner.
	"SetSetting", -- (key: "music" | "sfx" | "lowGraphics" | "hideOthers" | "volume", value) one of your own settings; booleans, and volume 0 to 5
	"TipSeen", -- (name: string) a first-session tip was shown, so it never shows again. Only known tip names count.
	"RingTap", -- (glowId: number) your Lob Ring's glow was tapped: the next few hits count double. Only the shown id counts.
}

-- Client -> Server (RemoteFunction, returns { ok: boolean, err: string?, ... })
Remotes.Functions = {
	"GetData", -- () -> full snapshot of the caller's own save, or nil if it never loaded
	"OpenOrb", -- (id?) -> { ok, creature: Types.Creature?, isNew: boolean?, stardust: number?, err? } opens the orb you hold (id), else the oldest in your hand slots; only on the Reveal Cloud
	"PlaceCreature", -- (id, x, z) -> { ok, err? } puts an unplaced creature at (x, z) in your own home; only while you stand in it
	"SellCreature", -- (id) -> { ok, cash: number?, err? } sells one of your creatures (in hand or at home) for Formulas.sellPrice
	"PickUpCreature", -- (id) -> { ok, err? } takes one of your creatures at home back into a free hand slot
	"LockCreature", -- (id, locked: boolean) -> { ok, err? } locks or unlocks one of your creatures; a locked one can't be sold or fused
	"FuseCreatures", -- ({ id, id, id }) -> { ok, err?, creature, isNew, hidden, kind, gone } fuses three creatures from your hands at the Reveal Cloud (Shared/Fusing)
	"GetRanks", -- () -> { creatures = { top = { { name, value } }, rank: number?, value, beyond }, cash = { ... } } the UI boards and where you stand
	"BuyUpgrade", -- (kind: "launcher" | "orb" | "ring" | "home", tier) -> { ok, tier?, err? } buys that tier with Cash; any affordable tier above your own
}

-- Server -> Client (RemoteEvent)
Remotes.ServerEvents = {
	"Pitch", -- HookTypes.Pitch
	"HitResult", -- { hitId, powerGained, pitcherBonus, segments: {FlightSegment}, distance, biomeIndex, catch: HookTypes.Catch?, cashGained }
	"DataChanged", -- { [topLevelKey]: newValue } for keys changed since the last frame
	"RingHit", -- { lane, player: UserId, power, doubled: boolean } a hit at a home's Lob Rings popped (to everyone)
	"OtherReveal", -- { player: UserId, rank, species } someone opened an orb at the Reveal Cloud, to everyone else (they see it from the world)
	"OtherHit", -- { player: UserId, hitId, tier, segments: {FlightSegment}, distance } another player's lob, so everyone sees it (OthersController)
}

local FOLDER_NAME = "Remotes"

local classByName: { [string]: string } = {}
for _, name in Remotes.Events do
	classByName[name] = "RemoteEvent"
end
for _, name in Remotes.ServerEvents do
	classByName[name] = "RemoteEvent"
end
for _, name in Remotes.Functions do
	classByName[name] = "RemoteFunction"
end

local function getFolder(): Instance
	if RunService:IsServer() then
		local folder = ReplicatedStorage:FindFirstChild(FOLDER_NAME)
		if not folder then
			folder = Instance.new("Folder")
			folder.Name = FOLDER_NAME
			folder.Parent = ReplicatedStorage
		end
		return folder :: Instance
	end
	return ReplicatedStorage:WaitForChild(FOLDER_NAME)
end

local function get(name: string, className: string): Instance
	assert(classByName[name] == className, `Unknown {className} "{name}"`)
	local folder = getFolder()
	if RunService:IsServer() then
		local remote = folder:FindFirstChild(name)
		if not remote then
			remote = Instance.new(className)
			remote.Name = name
			remote.Parent = folder
		end
		return remote :: Instance
	end
	return folder:WaitForChild(name)
end

-- Server only: create every remote up front so clients never wait on a missing one.
function Remotes.CreateAll()
	assert(RunService:IsServer(), "Remotes.CreateAll is server-only")
	for name, className in classByName do
		get(name, className)
	end
end

function Remotes.Event(name: string): RemoteEvent
	return get(name, "RemoteEvent") :: RemoteEvent
end

function Remotes.Function(name: string): RemoteFunction
	return get(name, "RemoteFunction") :: RemoteFunction
end

return Remotes
