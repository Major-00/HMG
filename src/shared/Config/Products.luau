--!strict
-- Products: what the Shop menu lists (the HUD's Shop button; LOOP.md section 8). Its five tabs,
-- left to right: Featured, Limited Pets, Trails, Packs, Passes. Every id is 0 and nothing can be
-- bought yet: with an id of 0 an item shows "Coming soon" and never opens a purchase prompt.
-- Prices are not in code: they'll be read from Roblox (MarketplaceService:GetProductInfo) once
-- the products exist. Buying, gifting and the server's receipts come with M4 (gate G5).
-- The money rules (CLAUDE.md): Robux buys speed (Cash, 2x Cash, Luck, passes, boosts) and looks
-- (Stardust, limited pets). Never Power, distance, catches, a home creature, a lob ability or
-- fuse luck. So there is no 2x Power pass here, although the plan's old pass table lists one.
-- Orbs are Cash upgrades at the blue stall and are never listed here.

export type Product = {
	key: string,
	name: string,
	art: string?, -- Assets key of its picture, if it has one
	id: number, -- 0 until it exists on Roblox
	tag: string?, -- "Good value" and the like
}

export type Shelf = {
	title: string,
	kind: "pass" | "cash" | "stardust" | "boost" | "featured",
	items: { Product },
}

export type Tab = {
	title: string,
	shelves: { Shelf },
	note: string?, -- shown when the tab has nothing to list yet
}

local Products: { Tab } = {
	{
		title = "Featured",
		shelves = {
			{
				title = "Featured",
				kind = "featured",
				items = {
					{ key = "featured.pet", name = "This season's pet", id = 0 },
					{ key = "featured.group", name = "Free creature", id = 0, tag = "Join our group" },
				},
			},
		},
	},
	{
		title = "Limited Pets",
		shelves = {},
		note = "Limited pets arrive with the first season.",
	},
	{
		title = "Trails",
		shelves = {},
		note = "Trail looks, bought with Stardust, are coming.",
	},
	{
		title = "Packs",
		shelves = {
			{
				title = "Cash",
				kind = "cash",
				items = {
					{ key = "cash.1", name = "Cash Stack", art = "Ui.Shop.Cash1", id = 0 },
					{ key = "cash.2", name = "Cash Pile", art = "Ui.Shop.Cash2", id = 0, tag = "Good value" },
					{ key = "cash.3", name = "Cash Sack", art = "Ui.Shop.Cash3", id = 0, tag = "Great value" },
					{ key = "cash.4", name = "Cash Safe", art = "Ui.Shop.Cash4", id = 0, tag = "Most value" },
				},
			},
			{
				title = "Stardust",
				kind = "stardust",
				items = {
					{ key = "dust.1", name = "Handful", art = "Ui.Shop.Dust1", id = 0 },
					{ key = "dust.2", name = "Jar", art = "Ui.Shop.Dust2", id = 0, tag = "Good value" },
					{ key = "dust.3", name = "Chest", art = "Ui.Shop.Dust3", id = 0, tag = "Most value" },
				},
			},
			{
				title = "Boosts",
				kind = "boost",
				items = {
					{ key = "boost.serverluck", name = "Server Luck", id = 0 },
					{ key = "boost.luckyswing", name = "Lucky Swing", id = 0 },
				},
			},
		},
	},
	{
		title = "Passes",
		shelves = {
			{
				title = "Passes",
				kind = "pass",
				items = {
					{ key = "pass.cash2", name = "2x Cash", art = "Ui.Shop.PassCash", id = 0 },
					{ key = "pass.lucky", name = "Lucky", art = "Ui.Shop.PassLuck", id = 0 },
					{ key = "pass.hands", name = "More Hand Slots", id = 0 },
					{ key = "pass.auto", name = "Auto-Swing", art = "Ui.Shop.PassAuto", id = 0 },
				},
			},
		},
	},
}

return Products
