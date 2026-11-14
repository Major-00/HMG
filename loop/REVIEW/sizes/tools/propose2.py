import json, math, sys
sys.path.insert(0, '/private/tmp/claude-501/-Users-majorm-HMG/eb432076-ee7e-4913-a989-7e70e9faa3c4/scratchpad/sizes')
from propose import L, RANK, S
STEP, SPREAD = 1.25, 1.10
PEN = next(r for r in L if r['id'] == 'penguin')['P']
MAX_REACH, MAX_SPAN = 30, 35
out = []
for r in L:
    rank = RANK.index(r['rarity'])
    b = r['biome'] if r['biome'] > 0 else 3.5
    T = PEN * STEP ** rank * SPREAD ** ((b - 3) / 5)
    s = T / r['P']
    note = ''
    if r['rarity'] == 'mythic':
        s, note = 1.0, 'Mythic: as big as the home takes, unchanged'
    new = round(r['size'] * s * 2) / 2
    if new > MAX_REACH: new, note = MAX_REACH, 'capped at 30 studs (home)'
    s = new / r['size']
    if r['span'] * s > MAX_SPAN:
        s = MAX_SPAN / r['span']; new = math.floor(r['size'] * s * 2) / 2; s = new / r['size']; note = 'capped by wingspan (home)'
    r.update(target=T, new=new, s=s, note=note, newP=r['P'] * s)
    out.append(r)
json.dump(out, open(S + 'proposal.json', 'w'), indent=1)
for rar in RANK:
    print('==', rar)
    for r in sorted([x for x in out if x['rarity'] == rar], key=lambda x: (x['biome'] or 9, x['name'])):
        print(f"{r['name']:18s} b{r['biome']} {r['moves']:6s} {r['size']:4.1f}{'T' if r['tall'] else ' '} -> {r['new']:4.1f} (x{r['s']:.2f})  now {r['pw']:4.1f}w {r['pl']:4.1f}l {r['ph']:4.1f}h -> {r['pw']*r['s']:4.1f}w {r['pl']*r['s']:4.1f}l {r['ph']*r['s']:4.1f}h span {r['span']*r['s']:4.1f}  index {r['P']:.2f}->{r['newP']:.2f} (target {r['target']:.2f}) {r['note']}")
