--!strict
-- CreatureAnimator: plays a creature's animations from keyframe data (shared/CreatureAnims/<Name>,
-- made by MaP/tools/creature_export.py) straight onto its skinned mesh's bones (Bone.Transform).
-- Nothing is uploaded as an animation, and nothing replicates: each client poses what it sees.
--   local animator = CreatureAnimator.new(model, data)   -- model: the skinned creature, at rest
--   animator:Pose(clip, seconds, blend?)   -- pose every bone as `clip` is at `seconds` (it loops).
--                                             blend false: the nearest sample (cheaper, for far ones)
--   animator:Rest()                        -- back to the rest pose
--   animator.clips[clip].time              -- a clip's length in seconds
-- The data stores, per bone and sample, the bone's turn since rest relative to its parent's, in
-- model space. Each bone's Transform is that turn seen from the bone's own rest orientation,
-- which is read from the model itself, so it doesn't matter how the importer oriented the bones.
-- The poses for a clip are worked out once per animator, on first use. Cost when playing: one
-- CFrame lerp and one write per bone.

local CreatureAnimator = {}
CreatureAnimator.__index = CreatureAnimator

export type Animator = typeof(setmetatable({} :: {
	clips: { [string]: any },
	_bones: { Bone? },
	_rest: { CFrame },
	_scale: number,
	_poses: { [string]: { { CFrame } } },
	_data: any,
}, CreatureAnimator))

-- `model` must be in its rest pose (every Bone.Transform identity). `length` is the model's own
-- length along its facing axis, in studs, so offsets in the data scale to it.
function CreatureAnimator.new(model: Model, data: any): Animator
	local pivot = model:GetPivot()
	local byName: { [string]: Bone } = {}
	for _, d in model:GetDescendants() do
		if d:IsA("Bone") then
			byName[d.Name] = d
		end
	end
	local bones, rest = {}, {}
	for i, name in data.bones do
		local bone = byName[name]
		bones[i] = bone
		rest[i] = if bone then (pivot:Inverse() * bone.WorldCFrame).Rotation else CFrame.identity
	end
	local _, size = model:GetBoundingBox()
	local self = setmetatable({
		clips = data.clips,
		_bones = bones,
		_rest = rest,
		_scale = if data.length > 0 then size.Z / data.length else 1,
		_poses = {},
		_data = data,
	}, CreatureAnimator)
	return self
end

-- Every sample of a clip as one Transform per bone.
function CreatureAnimator._build(self: Animator, clipName: string): { { CFrame } }
	local clip = self.clips[clipName]
	local count = #self._data.bones
	local moverIndex: { [number]: number } = {}
	for m, name in clip.moves do
		moverIndex[table.find(self._data.bones, name) :: number] = m
	end
	local poses = {}
	for s, sample in clip.samples do
		local row = table.create(count)
		for i = 1, count do
			local o = (i - 1) * 4
			-- CFrame.new(x, y, z, qX, qY, qZ, qW); the data lists w first
			local turn = CFrame.new(0, 0, 0, sample[o + 2], sample[o + 3], sample[o + 4], sample[o + 1])
			local m = moverIndex[i]
			if m then
				local p = count * 4 + (m - 1) * 3
				turn = CFrame.new(sample[p + 1] * self._scale, sample[p + 2] * self._scale, sample[p + 3] * self._scale) * turn
			end
			local r = self._rest[i]
			row[i] = r:Inverse() * turn * r
		end
		poses[s] = row
	end
	self._poses[clipName] = poses
	return poses
end

function CreatureAnimator.Pose(self: Animator, clipName: string, seconds: number, blend: boolean?)
	local clip = self.clips[clipName]
	if clip == nil then
		return
	end
	local poses = self._poses[clipName] or self:_build(clipName)
	local last = #poses
	if last == 0 then
		return
	end
	local at = if clip.time > 0 then (seconds % clip.time) * clip.fps else 0
	local a = math.clamp(math.floor(at) + 1, 1, last)
	local b = math.min(a + 1, last)
	local t = at - math.floor(at)
	local rowA, rowB = poses[a], poses[b]
	if blend == false or a == b then
		local row = if t > 0.5 then rowB else rowA
		for i, bone in self._bones do
			if bone then
				bone.Transform = row[i]
			end
		end
		return
	end
	for i, bone in self._bones do
		if bone then
			bone.Transform = rowA[i]:Lerp(rowB[i], t)
		end
	end
end

function CreatureAnimator.Rest(self: Animator)
	for _, bone in self._bones do
		if bone then
			bone.Transform = CFrame.identity
		end
	end
end

return CreatureAnimator
