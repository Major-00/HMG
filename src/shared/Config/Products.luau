--!strict
-- Products: what the Robux shop lists (the HUD's Shop button). First pass, Nov 10: the shelves
-- and their order only. Every id is 0 and nothing can be bought yet: prices, amounts and the
-- server's side of a purchase come with M4 and gate G5 (LOOP.md). A product with id 0 shows
-- "Soon" and never opens a purchase prompt.
-- The money rules (CLAUDE.md): Robux buys speed (Cash, 2x Cash, 2x Luck, passes) and looks
-- (Stardust, limited pets). Never Power, distance, catches, a home creature or fuse luck.

export type Product = {
	key: string,
	name: string,
	line: string, -- what it does, in a few words
	art: string, -- Assets key of its picture
	id: number, -- 0 until it exists on Roblox
	tag: string?, -- "Good value" and the like
}

export type Shelf = {
	title: string,
	kind: "pass" | "cash" | "stardust",
	items: { Product },
}

local Products: { Shelf } = {
	{
		title = "Passes",
		kind = "pass",
		items = {
			{ key = "pass.cash2", name = "2x Cash", line = "Creatures earn double", art = "Ui.Shop.PassCash", id = 0 },
			{ key = "pass.luck2", name = "2x Luck", line = "Luckier catches", art = "Ui.Shop.PassLuck", id = 0 },
			{ key = "pass.auto", name = "Auto-Swing", line = "Lobs for you", art = "Ui.Shop.PassAuto", id = 0 },
		},
	},
	{
		title = "Cash",
		kind = "cash",
		items = {
			{ key = "cash.1", name = "Cash Stack", line = "", art = "Ui.Shop.Cash1", id = 0 },
			{ key = "cash.2", name = "Cash Pile", line = "", art = "Ui.Shop.Cash2", id = 0, tag = "Good value" },
			{ key = "cash.3", name = "Cash Sack", line = "", art = "Ui.Shop.Cash3", id = 0, tag = "Great value" },
			{ key = "cash.4", name = "Cash Safe", line = "", art = "Ui.Shop.Cash4", id = 0, tag = "Most value" },
		},
	},
	{
		title = "Stardust",
		kind = "stardust",
		items = {
			{ key = "dust.1", name = "Handful", line = "", art = "Ui.Shop.Dust1", id = 0 },
			{ key = "dust.2", name = "Jar", line = "", art = "Ui.Shop.Dust2", id = 0, tag = "Good value" },
			{ key = "dust.3", name = "Chest", line = "", art = "Ui.Shop.Dust3", id = 0, tag = "Most value" },
		},
	},
}

return Products
