# GeekQuestAI r8: the "Machine Room" look

A graphics revamp like the one MiniGodus had in its r9 and r10. The rules of the game, the save format, the web pages, WiFi, the rescue
network and safe mode do not change. A game saved by r4 to r7 must load.

## What was learned from MiniGodus r8 to r10, and what it means here
| Learned there | Here |
|---|---|
| Sprites with their own size and colours look far better than 16x16 tiles from one 16 colour palette | Every object is a sprite of its real size, painted by code (`art/`), in one of about 20 shared 16 colour palettes |
| Small 3D models rendered to pixel art (`art/r3.py`) give one light, one shadow, one outline for everything | Racks, panels, towers, truck, pumps, desks and robots are models; the technician and the icons are painted by hand |
| Bars: white on black, bold letters, larger | Same letters (Inter Bold). TLOPS stays green, red in an alarm |
| r9 was beautiful but walked at 10 pictures a second, because whole strips were redrawn; r10 fixed it with 24 px blocks | Blocks from the start: a signature per block finds what changed, only that is drawn and sent |
| Anything that animates everywhere at once is a hitch | r7 redrew the whole screen twice a second. Now each LED, fan, wave and wire animates on its own block and in its own phase |
| Measure on a simulated chip (`tools/clockbench`) before release | Same tool, same limits, plus r7 as the baseline |
| Compare parts with a full redraw pixel for pixel (`test_dirty`) | Same test |
| Old art and renderer go to `archive/`, not to a switch in the code | `archive/r7/` |
| Update page, recovery layer and flash code are left alone; the drawing loop is the one firmware change | Same drawing loop as MiniGodus r10 (`gc_dirty_cols`, `gc_render_part`, `lcd::pushRect`), recovery revision 16 |

Not needed here: camera work (every room is one fixed screen) and height maps.

## Look
Seen from the front and above, light from the top left, as in MiniGodus, but modern: clean floors, dark machines, coloured light.
- **Every room has its own colour.** Server hall: cool slate floor, navy wall, light strip in the floor's colour (teal, violet, amber, green for floors 1 to 4).
  Network room: dark floor, wall full of switches. Dock: concrete, yellow markings, asphalt. Water plant: white tiles, blue pool. Farm: meadow under a real
  sky with hills. Office: wooden floor, rug, windows. Store: warm tiles, full shelves.
- **Things have height.** Back walls are two tiles high; racks are 28 px, towers over 40 px high. The technician (16x24) walks behind and in front of them.
- **Light that means something.** LEDs, screens and windows keep their colour when the room is dark. Rack type by colour: CPU green, GPU violet and
  amber, liquid cooled cyan with tubes. Not yet online: one red light. Empty frame: open rails.
- **Cables** lie in trays on the racks and in a channel along the middle aisle, each with a light and a dark side.
- **Rogue robots** have red eyes, crew robots cyan ones.

## Renderer (`lib/gamecore/src/gfx.cpp`, art in `gfx_art.h`)
1. The game keeps its 15x15 maps of ids (`T_*`); they still decide where one can walk. The renderer turns them into pictures and changes nothing in the game.
2. A strip is painted in this order: floor texture (32x32, 4 bits, own palette), wall, floor marks and flat cables, sprites from back to front (sorted by the row
   they stand on), overhead things, weather, light.
3. Sprite: 4 bits a pixel, rows padded to 8 pixels so that the clock reads flash 32 bits at a time and skips empty words. Colour 0 is clear, 15 is ground
   shadow, the others come from the sprite's palette. Each palette has a mask of the colours that glow (never tinted).
4. All palettes are resolved into RAM when the tint or the colour depth changes, not per pixel.
5. Signature: `gfx_tick()` hashes what each 24x16 block shows (sprite, place, frame, palette) and marks the blocks whose hash changed. Things that change rarely (the
   maps, the racks, the tint) are one hash; when it changes everything is redrawn.

## Budgets
| what | r7 | r8 limit |
|---|---|---|
| `quest` image | 387360 B | 450000 B (CI fails at 481280) |
| static RAM | - | +4 KB |
| full redraw of a room (`tools/clockbench`) | measured there | at most 2 times r7 |
| average redraw per tick while he walks | measured there | less than r7 |

## Acceptance
- `test_dirty`: marked blocks drawn over the last picture equal a full redraw, in every room and mission, day, night, rain and snow, while he works and fights.
- `test_dc` (rules, saves, six weeks) passes unchanged. `check_bin`, lint, recovery guard and the update page checks pass in CI.
- README with new screenshots of every room, preview, release "GeekQuestAI r8" with notes for r8 only.

## Measured (tools/clockbench, units of 3.125 instructions; no flash or SPI timing)
| | r7 | r8 |
|---|---|---|
| full redraw: hall, farm, office | 374, 352, 304 thousand | 526, 471, 356 thousand (at most 1.5 times r7) |
| average tick, he makes his rounds | 95 thousand, 14300 pixels sent | 80 thousand, 4200 pixels |
| average tick, farm on a clear day | 39 thousand, 6100 pixels | 72 thousand, 5400 pixels |
| average tick, farm in the rain | 231 thousand, 32700 pixels | 218 thousand, 17900 pixels |
| static RAM of the game core | 9.6 KB | 13.8 KB |

The clear farm costs more to work out than in r7 (moving cleaners, clouds and turbines), but it is far below one picture's time. The art is 55 KB:
rows of pixels that are equal are stored once (`GFX_ROW`), which saved 13 KB.
