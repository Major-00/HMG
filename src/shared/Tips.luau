--!strict
-- Tips: the first-session tips (Implementations, Hand slots). Each arrives with its moment, one
-- at a time, shows once per save (save `tips`), can be skipped with a tap and never blocks a
-- lob. The client shows them (TipsController); the server only remembers which were shown.

local Tips = {
	catch = "You caught something! Take your orb to the Reveal Cloud",
	open = "Open your orb to see who caught it",
	place = "Walk into your home to place it",
	full = "Open your orbs and take them home to catch again",
	index = "Every creature you reveal stays here, even after you sell it",
	rings = "Stand here and your Lob Rings train your Lob Power",
	fuse = "You have 3 of a kind! Carry them to the Reveal Cloud to fuse them",
}

return Tips
