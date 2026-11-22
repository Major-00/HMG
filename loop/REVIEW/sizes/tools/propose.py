import json, math, sys
sys.path.insert(0, '/private/tmp/claude-501/-Users-majorm-HMG/eb432076-ee7e-4913-a989-7e70e9faa3c4/scratchpad/sizes')
from index import load, S
sil = json.load(open(S + 'sil2.json'))
L = load()
RANK = ['common', 'uncommon', 'rare', 'epic', 'legendary', 'mythic']
for r in L:
    rec = sil[r['key']]
    pose = 'Flight' if r['moves'] == 'flier' else 'Idle'
    if pose not in rec: pose = 'Hover' if 'Hover' in rec else list(rec)[0]
    s = rec[pose]; k = r['k']
    r['pose'] = pose
    r['A'] = (s['side'] + s['front'] + s['top']) / 3 * k * k
    r['P'] = math.sqrt(r['A'])
    bb = s['bb']; r['pw'], r['pl'], r['ph'] = [(bb[1][i] - bb[0][i]) * k for i in range(3)]
    # widest it ever gets (hover, wings out)
    r['span'] = max((v['bb'][1][0] - v['bb'][0][0]) * k for v in rec.values())
    r['maxl'] = max((v['bb'][1][1] - v['bb'][0][1]) * k for v in rec.values())
if __name__ == '__main__':
    for rar in RANK:
        print('==', rar)
        for r in sorted([x for x in L if x['rarity'] == rar], key=lambda x: (x['biome'], x['name'])):
            print(f"{r['name']:18s} b{r['biome']} {r['moves']:6s} size {r['size']:2d}{'T' if r['tall'] else ' '} posed {r['pw']:5.1f}w {r['pl']:5.1f}l {r['ph']:5.1f}h span {r['span']:5.1f}  P {r['P']:5.2f}  P/size {r['P']/r['size']:.2f}")
