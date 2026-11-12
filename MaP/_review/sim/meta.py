M = {}
def add(biome, rows):
    for n, label, rar, size in rows:
        M[n] = (label, biome, rar, size)
add("Meadow", [("rooster","Rooster","Common",6),("duck","Duck","Common",6),("peacock","Peacock","Uncommon",9),("swan","Swan","Rare",11),("pegasus","Pegasus","Epic",15),("bloomdragon","Bloom Dragon","Legendary",20),
    ("quail","Quail","Common",6),("hoopoe","Hoopoe","Uncommon",9),("magpie","Magpie","Uncommon",9),("goldenpheasant","Golden Pheasant","Rare",11)])
add("Highlands", [("goose","Goose","Common",7),("ostrich","Ostrich","Common",7),("crane","Crane","Uncommon",9),("eagle","Eagle","Rare",12),("griffin","Griffin","Epic",16),("thunderbird","Thunderbird","Mythic",26),
    ("skylark","Skylark","Common",7),("capercaillie","Capercaillie","Uncommon",9),("peregrine","Peregrine","Rare",12),("huma","Huma","Epic",16)])
add("Tundra", [("penguin","Penguin","Common",7),("snowyowl","Snowy Owl","Uncommon",9),("raven","Raven","Uncommon",10),("icewyvern","Ice Wyvern","Rare",13),("frostroc","Frost Roc","Epic",13),("frostdragon","Frost Dragon","Legendary",22),
    ("arcticbumblebee","Arctic Bumblebee","Common",7),("loon","Loon","Common",7),("waxwing","Waxwing","Uncommon",10),("pinkprominent","Pink Prominent","Rare",13)])
add("Jungle", [("dodo","Dodo","Common",8),("toucan","Toucan","Uncommon",10),("macaw","Macaw","Rare",14),("hummingbird","Hummingbird","Rare",14),("ruingargoyle","Ruin Gargoyle","Epic",18),("featheredserpent","Feathered Serpent","Legendary",23),
    ("hoatzin","Hoatzin","Common",8),("cassowary","Cassowary","Common",8),("shoebill","Shoebill","Uncommon",10),("birdofparadise","Bird of Paradise","Rare",14)])
add("Reef", [("seagull","Seagull","Common",8),("flyingsquid","Flying Squid","Uncommon",10),("pelican","Pelican","Uncommon",11),("flamingo","Flamingo","Rare",14),("skymanta","Sky Manta","Epic",19),("tidedragon","Tide Dragon","Mythic",29),
    ("oystercatcher","Oystercatcher","Common",8),("flyingfish","Flying Fish","Common",8),("frigatebird","Frigatebird","Uncommon",11),("albatross","Albatross","Rare",10)])
add("Geyser", [("cardinal","Cardinal","Common",9),("vulture","Vulture","Uncommon",11),("secretarybird","Secretary Bird","Rare",15),("cockatrice","Cockatrice","Epic",20),("magmadragon","Magma Dragon","Legendary",25),("phoenix","Phoenix","Mythic",30),
    ("groundhornbill","Ground Hornbill","Common",9),("roller","Roller","Uncommon",11),("bennu","Bennu","Rare",15),("stymphalianbird","Stymphalian Bird","Epic",16)])
add("Hidden", [("cloudpuff","Cloud Puff","Rare",14),("orbstag","Orb Stag","Legendary",18),("skywhale","Sky Whale","Mythic",28),("isleturtle","Isle Turtle","Mythic",30)])
