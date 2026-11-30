# 3D chip page (`index.html`): notes

`index.html` is the site's front page, a 3D chip (an AMD Ryzen package) that leads into the story. The other pages
are the story (`story/index.html`), the who-builds dashboard (`prototype-who-builds/`), the country-share page
(`country-share/`) and the archived Chip Policy Shock Map (`archive/chip-policy/index.html`, no longer linked from this page). Each part of the chip is one part of the story:
point at it to preview it, click to go there. It opens by double-click like the rest of the site (no server, no
internet needed; Google Fonts load when online and fall back to Georgia/Helvetica when not).

## What's on the chip

| Section | Part of the chip | Opens | Lights up in |
|---|---|---|---|
| Who builds AI | the raised metal lid with the AMD RYZEN logo | `story/index.html#frame1` (Frame 1) | green `#8fd16a` (universities) |
| The compute race | the glowing die under the lid | `story/index.html#frame3` (Frame 3) | amber `#f2b84b` (companies) |
| The field is narrowing | the floor of the window around the die | `story/index.html#frame4` (Frame 2) | white `#e8ecf6` |
| US vs China | the left and right sides of the white frame | `story/index.html#race` (start of section 3) | blue `#3987e5` (US, left) and salmon `#f0807b` (China, right) |
| Put it together | the layered outer edge (glowing strips and lights), and the frame's front and back | `story/index.html#message` (section 4) | violet `#b6a8ff` |

When a section is lit (pointing at its part, or hovering or focusing its menu row), its part takes on the section
color: the surface shifts toward that color, its glowing circuitry or lights turn that color, its edges get a colored
rim (the frame also gets a colored outline), and the halo under the chip turns that color too (US vs China keeps the
cyan halo, since it lights two colors). The rest of the chip dims by about 45%. The change eases in and out over
about 200 ms. The lid's lettering stays dark, so it stays readable when the lid is green. The menu row's dot and left
edge brighten in the same color, and the floating label on the chip uses it for its name, border and top bar.

**Intro:** right after the 22 opening pulses, each part lights up once in its section color, in menu order, 0.6 s
each, then the chip returns to normal. It runs once per visit, is skipped as soon as the reader points at a part or
a menu row, and is off with reduced motion and in `?capture=1` (add `&tour=1` to include it in a capture).

There are no numbered markers on the chip. Navigation is in plain words:

- **Section menu** next to the chip on desktop (below it on phones): five rows, each with a color dot, the section
  name and a one-line takeaway. Hovering or focusing a row lights that part of the chip and shows its label there.
  Each row is a normal link, so keyboard and screen readers work.
- **Pointing at the chip** lights the part, highlights its row in the menu, and shows a small label at the part with
  the section name, the one-line takeaway and "Click to open". Clicking opens the section.
- **Phones:** the first tap on a part previews it in a card placed below the chip (so it never covers the chip),
  with the full takeaway and an "Open this part" link; a second tap on the same part opens it.
- "Start the story" stays the main button. The hint reads "Point at the chip or pick a section".

**Data on the chip** (explained on the page under "What the glow means"):

- The blue bar on the frame's left side runs 57% of the way from the front edge to the back: the US share of notable
  models in 2024 to 2026 (166 of 289). The salmon bar on the right side runs 32%: China (92 of 289). Each bar sits in a
  dark slot that is the full 100%. These are computed from `country-share/data/country_share.js`, so they update if
  the data is rebuilt.
- When the page opens, the die and the edge lights pulse once for each of the 22 US export-control events in
  `data/events.csv`, and the line under the chip names each one.

Every number on the cards is one the story already uses and `scripts/check_story_numbers.py` verifies, except the
Chip policy card's Nvidia range, which comes from the event data in `country-share/data/country_share.js`.

**Story links and frame ids.** Since the Nov 2026 story restructure, the story's element ids keep their original
frame numbers while the visible "Frame N" labels follow the new order (`#frame4` is shown as Frame 2, `#frame3` as
Frame 3, and so on; the old `#frame2` and `#frame6` no longer exist). The links above point at ids, so if the story is
reordered again, check `SECTIONS` in `chip/chip.js`. The chip's section order (who, compute, narrow, race, policy)
was not changed to match the story's new order (shift, narrowing, cost, two countries).

**Colors.** The section colors follow the story's red-green-safe palette (Nov 2026): universities `#3b8a12` (text and
glow `#8fd16a`), companies `#eca738` (`#f2b84b`), US `#3987e5`, China `#f0807b`. Chip policy keeps its violet `#b6a8ff`;
in the story itself, magenta `#c34994` now means "both" (US + China, or university + company).

Glow: the die circuitry, the two edge strips and the row of edge lights glow cyan, with a soft cyan haze around the
die and under the chip, and a bloom pass that only catches the glowing parts (the silver frame and the lid stay
crisp). Motion: slow sway, gentle mouse parallax, drag to turn (limited angles), a visible "breathing" of the glow
(about 5 seconds per breath), an occasional
light pulse running along the edge strips or across the die, and a rare, very short flicker. All of it stops when the
tab is hidden or the chip is scrolled off screen, and none of it runs for readers who set "reduce motion" (the chip
then sits still).

## Embedding it in another page

`index.html?embed=1` shows only the chip, its hover labels, the event line and the model credit.
`&bg=04060d` sets the background color (hex, no #) so the chip has no visible box on a darker page. Clicks open the
section in the whole window, not inside the frame. For example:

```html
<iframe src="index.html?embed=1&bg=04060d" title="3D chip: each part opens one part of the story"
        loading="lazy" style="width:100%;height:min(70vh,560px);border:0"></iframe>
```

Cost to keep in mind: the chip adds about 0.9 MB of JavaScript (0.13 MB model + 0.75 MB three.js) to whatever page
loads it, and it needs WebGL. Without WebGL the page says so and the list of links still works.

## The model and its materials

Source: "AMD Ryzen 7 8745HS Processor 3D Tech Render" (royalty-free license), in `../chip_assets/amd/`: the scene as
`AMD.fbx` and `AMD.obj`, the creator's reference render (`AMD.png`) and textures (`tex/`). The `.c4d` file is not used.
The FBX keeps the part names, so it is the one the build reads.

The scene's materials were Octane placeholders with no textures, so the page sets its own (in `chip/chip.js`,
`styleModel`), matched to the reference render and toned to the site's navy:

| Part (name in the model) | Material |
|---|---|
| `frame`, `frame_wall` | silver-white top plate with the window cut out |
| `lid` | brushed metal (fine streaks drawn in code as a roughness map) |
| `logo` | the AMD RYZEN 7 8745HS lettering, dark gray, kept as in the model |
| `die` | dark, with cyan circuitry glowing from `tex/Tech 002.png` (center crop, 512 px) |
| `floor` | dark interposer with gray circuitry from `tex/查看图片.png` (crop, 1024 px) |
| `layer_top`, `layer_mid`, `layer_base` | dark glossy layers of the edge |
| `strip_top`, `strip_low`, `edge_lights` | glowing edge strips (a thin bright line through each) and the row of 100 small edge lights |
| `wall` | four faint light walls rising from the die toward the lid, fading upward |

Left out of the page: the background "circuit city", the two ground planes, the lights and camera, and two thin light
rods. The glow uses the site's blue pushed slightly toward cyan (`#4cc9f0`) and is kept modest: bloom only touches
the brightest lights.

## Files

```
index.html                        the page
chip/chip.js                      scene, materials, region glow shader, hover/click/drag, clock, capture and embed modes
chip/chip.css                     layout (same navy theme, fonts and colors as story/story.css)
chip/chip_amd_model.js            the optimized model as base64 (window.CHIP_GLB_B64), 127 KB
chip/chip_amd.glb                 the same model as a normal file, 95 KB (for a 3D viewer or a web server)
vendor/three/three.chip.min.js    three.js r170 + GLTFLoader + meshopt decoder + bloom, one plain script (754 KB)
vendor/three/LICENSE              three.js MIT license
scripts/chip/                     build tools: build_amd_model.mjs, three_entry.js, package.json; test_chip_page.py
screenshots/chip/                 test screenshots
```

Unused, kept on disk: `chip/chip.glb` and `chip/chip_model.js` (the earlier "Microchip - Prototype" model, no longer
loaded by any page), `scripts/chip/build_chip_model.mjs` (its build script) and `chip/chip_glb_backup.js` (the page
script that went with it). They can be left out of the zip.

Why base64 and a plain script: browsers block `fetch()` of local files and ES module imports on `file://`, but a
normal `<script src>` works, so the model and three.js are both loaded that way.

## Rebuilding (only if the model or three.js version changes)

```bash
cd scripts/chip && npm install
npm run amd       # reads ../chip_assets/amd/AMD.fbx and two textures, writes chip/chip_amd.glb and chip/chip_amd_model.js
npm run three     # writes vendor/three/three.chip.min.js
python scripts/chip/test_chip_page.py   # from the repo root: opens the page headless, fails on console errors
```

If you run `npm install` there, don't zip or commit `scripts/chip/node_modules/`.

What the build does: keeps only the chip's parts and names them (the table above), turns the model so the reference
render's camera side faces the page's camera, scales and centers it, gives the textured parts flat top-down texture
coordinates, lifts the lettering a hair above the lid so the two never flicker, merges the 100 edge lights into one
mesh, crops and shrinks the two textures to WebP, and compresses the mesh data with meshopt. Result: 95 KB.

## Filming it later (for devices without WebGL)

`index.html?capture=1` shows only the chip, full window, with a fixed camera path and no UI. Everything that moves is a
function of one clock, so frames are repeatable:

- `window.__setTime(t)` draws the frame at `t` seconds and holds the clock there (`__setTime(null)` resumes).
- It also follows the portfolio bake rig's handshake: it sets `window.__heroReady = true` when loaded, and while
  `window.__capPause` is false it draws `window.__capT` and sets `window.__mixerLastT` to it.
- `&dpr=2` sets the pixel ratio. `&events=1` includes the 22 opening pulses (left out by default so loops are seamless).
- Glitch times and light pulses come from a fixed seed, so two bakes match.

## Design references

- The creator's own render, `../chip_assets/amd/AMD Ryzen 7 8745HS Processor 3D Tech Render/AMD.png`: the target look.
  Taken from it: silver-white frame, dark window with gray circuitry, brushed lid with dark lettering, cyan die and
  edge glow, and a front-on view from above. The page's camera sits lower (38 degrees above the chip instead of
  about 55) and turns slightly, so the layered edge and the lid both show.
- NVIDIA H100 press render (via Hot Hardware, https://hothardware.com/news/h100-hopper-gpu-gets-pictured): a dark
  package with a glossy die whose circuitry glows. Taken: keep the die dark and let only its circuitry glow.
- Intel Core i7-12700K top view (Wikimedia Commons,
  https://commons.wikimedia.org/wiki/File:Intel_CPU_Core_i7_12700K_Alder_Lake_top.jpg): a metal heat spreader catches
  light as a soft, even sheen. Taken: the lid is a matte-brushed metal, not a mirror.
- Apple M1 package photo (Wikimedia Commons, https://commons.wikimedia.org/wiki/File:Apple_M1.jpg): a silver lid with
  dark lettering on a separate substrate. Taken: dark gray lettering, slightly rough, so it reads at small sizes.

Proportions are the model's own: package 3.53 x 2.14 units (about 1.65:1), lid 1.53 x 1.23 (about 43% of the
package's width), window 2.29 x 1.68, total height 1.23 with the lid floating 0.69 above the frame, as in the render.

## Credit

3D model: "AMD Ryzen 7 8745HS Processor 3D Tech Render", royalty-free license, materials modified. This is in the page
footer, the embed view, `story/README.md` and `M8_README_for_team.md`. Please also list it in the process book's
sources. The AMD and Ryzen names and logo belong to AMD and are part of the model as its creator made it.
