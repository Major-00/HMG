import json, re, math
S='/private/tmp/claude-501/-Users-majorm-HMG/eb432076-ee7e-4913-a989-7e70e9faa3c4/scratchpad/sizes/'
d=json.load(open(S+'measure.json'))
rows=[]
for m in re.finditer(r'\{ "(\w+)", "([^"]+)", "(\w+)", (\d), "(\w+)", "(\w+)", (\d+), rgb\([^)]*\), rgb\([^)]*\)(, true)? \}', open('src/shared/Config/Creatures.luau').read()):
    id,name,rar,biome,moves,rig,size,tall=m.groups()
    key=''.join(w[0].upper()+w[1:] for w in name.split(' '))
    rows.append(dict(id=id,name=name,rarity=rar,biome=int(biome),moves=moves,rig=rig,size=int(size),tall=bool(tall),key=key))
FLAT=re.compile(r'^(Wing|Fin|Fan|Fluke)')
def load():
    out=[]
    for r in rows:
        o=[o for o in d[r['key']]['objects'] if o['name']==r['key']][0]
        a=o['bb']['_all']; dims=[a[1][i]-a[0][i] for i in range(3)]  # x width, y length, z height
        reach=dims[2] if r['tall'] else dims[1]
        k=r['size']/reach   # blend -> config size
        vol=sum(v for g,v in o['vol'].items() if not FLAT.match(g))
        body=o['vol'].get('Body',0)
        r2=dict(r); r2.update(k=k,w=dims[0]*k,l=dims[1]*k,h=dims[2]*k,B=(vol**(1/3))*k,body=(body**(1/3))*k if body>0 else 0)
        out.append(r2)
    return out
if __name__=='__main__':
    L=load()
    RANK=['common','uncommon','rare','epic','legendary','mythic']
    for rar in RANK:
        print('==',rar)
        for r in sorted([x for x in L if x['rarity']==rar], key=lambda x:(x['biome'],x['name'])):
            P=math.sqrt(r['B']*r['size'])
            print(f"{r['name']:18s} b{r['biome']} {r['moves']:6s} size {r['size']:2d}{'T' if r['tall'] else ' '} k{r['k']:.2f} dims {r['w']:5.1f}w {r['l']:5.1f}l {r['h']:5.1f}h  bulk {r['B']:5.2f} torso {r['body']:5.2f}  P {P:5.2f}")
