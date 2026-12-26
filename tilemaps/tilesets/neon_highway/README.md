# Neon Highway tileset

Tileset for the ReBourne Level 3 bike chase (Neon Highway).

All art is pixel-level procedural drawing in `build_tileset.py`. The sheet is
reproducible: run the builder and every tile is redrawn the same way.
The builder also writes a tile index (`neon_highway_tiles.json`) and a
1280 x 720 mockup (`preview_highway.png`) that lays the tiles out with the
same rules as the game.

## Files

| File | What it is |
|---|---|
| `neon_highway_tileset.png` | 1024 x 384 px sheet, 16 columns x 6 rows of 64 x 64 px tiles |
| `neon_highway_tiles.json` | Tile index: name, index, col, row, x, y, tag, note, groups, baselines |
| `preview_highway.png` | 1280 x 720 mockup built from the tiles (plus the sky gradient and lane dashes) |
| `build_tileset.py` | Build script: `python3 build_tileset.py` |

Sheet size is fixed at 1024 x 384. `highwayTilesetReady()` in `index.html`
checks these numbers before drawing the tiled backdrop.

## Sheet layout (row, col 0-15)

| Row | Cols 0-7 | Cols 8-15 |
|---|---|---|
| 0 | `far_roof_0..7` (roof shapes, transparent above) | `far_wall_0..7` (stackable facades) |
| 1 | `mid_roof_0..7` (tower tops, neon signs, dishes) | `mid_wall_0..7` (stackable facades) |
| 2 | `mid_neon_0..7` (one-shot signs and screens) | `mid_base_0..7` (street-level tower bases) |
| 3 | `shop_base_0..7` (ARCADE, NET CAFE, RAMEN, HOTEL, CLUB, MARKET, GARAGE, LAUNDRY) | `shop_top_0..7` (roof and neon sign for the same eight shops) |
| 4 | `road_top`, `road_a`, `road_b`, `road_c`, `road_d`, `road_kerb`, `jersey_a`, `jersey_b` | `lamp_pole`, `lamp_head`, `sign_speed`, `gantry_post`, `gantry_beam`, `gantry_sign_l`, `gantry_sign_r`, `sign_chevron` |
| 5 | `rail_beam`, `rail_pillar`, `rail_car_0`, `rail_car_1`, `rail_car_head`, `rail_car_tail`, `cloud_a`, `cloud_b` | `billboard_a`, `billboard_b`, `water_tank`, `antenna`, `ac_unit`, `skybridge`, `sign_exit`, `road_grate` |

## Baselines

- **Base-aligned** (art bottom sits at cell y = 63): far and mid roofs, jersey
  barriers, signs on posts, rail cars, roof overlays (`billboard_a/b`,
  `water_tank`, `antenna`, `ac_unit`). Draw the cell at `baseY - 64`.
- **Top-aligned overlays**: `gantry_beam` (art in y 0-25), `rail_beam`
  (y 0-27), `road_kerb` (y 0-33), `road_grate` (x 4-43, y 2-15).
- **Hanging under a gantry beam**: `gantry_sign_l`, `gantry_sign_r` (two
  halves of one 128 px panel reading `NEON HWY` with an arrow) and
  `sign_exit` (`EXIT 3` with an arrow). Clamps sit in y 0-8, the panel below.
- **Flat roof**: `mid_roof_0` has its roof ledge at y = 40. Roof overlays sit
  on it when drawn 24 px above the roof cell (`topY - 24`).
- **Running tiles**: `far_wall_*`, `mid_wall_*` stack vertically;
  `far_wall_*`, `mid_roof_*`, `mid_base_*`, `gantry_beam`, `rail_beam`,
  `skybridge`, roadside and road tiles all meet their copy at a 64 px step.

## Game layout (`drawNeonHighwayBackground`)

Horizon at y = 430, building feet at y = 438 so the road covers them.
Columns are chosen by `hwyHash(column)` so the city is stable while it scrolls.

| Layer | Parallax | How it is built |
|---|---|---|
| Sky, moon | - | Canvas gradient and radial glow |
| Clouds | 0.025 / 0.04 | `cloud_a` row at y 42, `cloud_b` row at y 86 |
| Far skyline | 0.06 | 2-6 tile towers: `far_roof_N` over `far_wall_N`, alpha 0.92 |
| Haze | 0.15 | Gradient over the far layer bottom |
| Mid skyline | 0.15 | 3-5 tile towers, 12% gaps; `mid_roof_N`, `mid_wall_N`, a `mid_neon_N` feature row on taller towers, `mid_base_N` at the bottom; flat roofs may get a roof overlay |
| Elevated metro | 0.42 | `rail_beam` at y 190, `rail_pillar` every 192 px, 5-car train (`rail_car_head`, `rail_car_0`, `rail_car_1`, `rail_car_0`, `rail_car_tail`) passing every 5600 px of travel |
| Storefronts | 0.28 | 64 px columns, each `shop_top_N` over `shop_base_N` (310-438); occasional single alley shows the mid base |
| Roadside kit | 0.92 | `jersey` every 64 px, lamp every 512 px (`lamp_pole` x3 + `lamp_head`), sign and chevron every 1024 px, gantry every 1920 px (2 posts, 8 beam tiles, `NEON HWY` panel, `EXIT 3` panel) |
| Road | 1.0 | `road_top` at y 430, `road_a..d` rows at y 494/558/622, `road_kerb` at y 686, `road_grate` every 448 px |
| Traffic, dashes, shimmer | 0.7 / 1.0 | `drawRoadTraffic`, worn lane dashes at y 555 and 635, screen-blended wet sheen |

`highwayTilesetReady()` gates the tiled backdrop. If the sheet is missing or
too small, `drawLevel5Background()` falls back to the older painted-skyline
backdrop (`drawLegacyLevel5Background`).

## Palette

Deep night `#05010d`, far towers `#161b44`, mid towers `#0f0f26`, steel
`#1b1d34`, concrete `#21233a`, road `#10101a`, cyan `#4de1ff`, pink `#ff4d9d`,
violet `#9d7bff`, orange `#ff7a2a`, amber `#ffb347`, teal `#58f0d0`,
yellow `#ffec78`.
