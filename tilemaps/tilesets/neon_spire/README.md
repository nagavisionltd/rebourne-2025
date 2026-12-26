# Neon Spire tileset

Tileset for the ReBourne final level: the Neon Spire tower climb (Level 4, part 2).

All tile art comes from Nano Banana 3 (`google/gemini-nano-banana-3`) through OpenRouter.
The generated source images live in `assets_source/neon_spire_tileset/raw/`.
They were cropped, tinted and placed on a clean grid by `tilemaps/tilesets/neon_spire/` build steps.

## Files

| File | What it is |
|---|---|
| `neon_spire_tileset.png` | 768 x 320 px sheet, 12 columns x 5 rows of 64 x 64 px tiles, transparent background |
| `neon_spire_tiles.json` | Tile index: name, index, col, row, x, y, size, tag, note |
| `lift_door.png` | Lift door sprite, 128 x 192 px (2 x 3 tiles), transparent background |
| `preview_floor.png` | Mockup floor built only from the tiles, to check how they fit together |

## Sheet layout (row, col)

- Row 0: `wall_a`, `wall_b`, `wall_rib`, `window_a`, `window_b`, `window_c`, `window_d`, `ceiling_light`
- Row 1: `slab_left`, `slab_mid_a`, `slab_mid_b`, `slab_right`, `slab_single`, `bracket`, `shaft`, `hazard`
- Row 2: pink set (col 0-4), cyan set (col 5-9): `slab_<colour>_left|mid_a|mid_b|right|single`
- Row 3: purple set (col 0-4), orange set (col 5-9)
- Row 4: `facade_a`, `facade_b`, `rail`, `vent`

## Wired into the game

`index.html` now loads `neon_spire_tileset.png` and `lift_door.png` and draws the Spire with them in `drawLevel4BuildingBackground()` and `drawLevel4Rooftop()`:

- Room walls: ceiling light row, wall panels with ribs, two window bands and vents.
- Floor slabs: pink (lobby), cyan (operations), purple (R&D lab), orange (rooftop), with brackets under each slab and a hazard strip at the lift edge.
- Lift shaft built from `shaft` tiles; the cab door uses `lift_door.png`.
- Rooftop rail and tower facade built from `rail`, `facade_a` and `facade_b`.

If the sheet has not loaded, the old procedural drawing is used as a fallback.

## How to use

- Wall tiles: repeat `wall_a` / `wall_b`, drop `wall_rib` in as a column every few tiles, and run `window_a` + `window_b` (or `window_c` + `window_d`) as a band.
- Floors: the walk surface is the top edge of a slab tile. Start with `*_left`, repeat `*_mid_a` / `*_mid_b`, end with `*_right`. `*_single` is a one-tile platform.
- Colour sets match the game floors: pink = lobby, cyan = operations, purple = R&D lab, orange = rooftop.
- `bracket` hangs under a slab. `shaft` repeats top-to-bottom for the lift shaft. `hazard` is a warning strip. `lift_door.png` is the lift cab door.
- `facade_a` / `facade_b` tile under the rooftop deck for the tower face.

Game palette: walls `#111326` / `#191a30`, slab `#0c0d16`, steel `#23253b`, neon `#ff4d9d`, `#4de1ff`, `#9d7bff`, `#ffb347`, light `#ffd34d`.
