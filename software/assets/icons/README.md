# Icons (R6)

[Tabler Icons](https://github.com/tabler/tabler-icons) (MIT, see `LICENSE-tabler.txt`), outline style, rasterised to 28x28 black-on-transparent PNGs (2 px strokes, hard edges, no greys)
and named by tag. These file names are the vocabulary for `content/known_for.json`. A missing icon falls back
to a coloured bullet.

| Tag | Tabler icon |
| --- | --- |
| `art` | palette |
| `beach` | beach |
| `bike` | bike |
| `boat` | sailboat |
| `bridge` | building-bridge-2 |
| `castle` | building-castle |
| `church` | building-church |
| `city` | buildings |
| `coffee` | coffee |
| `desert` | cactus |
| `festival` | confetti |
| `fish` | fish |
| `food` | tools-kitchen-2 |
| `garden` | flower |
| `hike` | trekking |
| `lights` | sparkles |
| `market` | building-store |
| `monument` | building-monument |
| `mosque` | building-mosque |
| `mountain` | mountain |
| `music` | music |
| `nature` | trees |
| `pyramid` | pyramid |
| `shopping` | shopping-bag |
| `snow` | snowflake |
| `spa` | bath |
| `swim` | swimming |
| `temple` | building-pavilion |
| `train` | train |
| `volcano` | volcano |
| `wildlife` | paw |
| `wine` | glass-full |

The SVG sources are in `svg/`. To rebuild the PNGs (macOS only, uses Quick Look to draw the SVGs):

    python -m traveldreamer.icons_build
