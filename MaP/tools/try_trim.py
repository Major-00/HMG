# TRY (Nov 8, trim): fewer parts where they piled up. Load after try_trees3.py.
# Jungle: trees further apart. Clouds: fewer in every biome, each a little bigger, so the sky layers
# still read from the lane.
SPACING.update({"Biome04_JungleRuins": (30, 48)})
CLOUDS.update({"Biome02_WindyHighlands": (1.0, 0.35), "Biome03_Tundra": (1.5, 0.45),
               "Biome04_JungleRuins": (2.0, 0.55)})

_cloud_prev = cloud
def cloud(k, cx, y0, cz, w, h, rng):
    _cloud_prev(k, cx, y0, cz, w * 1.15, h * 1.1, rng)
