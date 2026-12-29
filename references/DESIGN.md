# A new design every time

The brand fixes the colours, the typefaces and the logo. Everything else is yours to choose, and it should come from the deck's world (SCENES.md).

## design.json: the shape of the page
```json
{ "bar": "foot", "progress": "rail", "head": "mask", "accent": "under", "label": "rule",
  "arrive": "side", "ground": "own", "flip": "wipe", "frame": "bare", "opens": "light" }
```
| Key | Choices |
|---|---|
| `bar` | `band` a strip along the top, `bare` no strip, `foot` at the bottom of the screen |
| `progress` | `groups` named bars, `rail` down the right edge, `line` one line on the edge of the screen, `ticks` a ruler, `chapters` small named sets at the left |
| `head` (how a headline lands) | `words` word by word, `mask` rises out of a line, `sweep` lights up from left to right, `settle` comes into focus |
| `accent` (the key phrase) | `ink` in the accent colour, `under` underlined, `marker` highlighted, `quiet` the rest goes grey |
| `label` (the small line on top) | `box`, `bare`, `rule`, `edge` |
| `arrive` | `rise`, `side`, `clip` |
| `ground` (behind the slides) | `dots`, `lattice`, `lines`, `plain`, or `own`, drawn in `src/ground.js` |
| `flip` (the change of theme) | `circle`, `wipe`, `lift`, `slant`, `doors` |
| `frame` (round the drawings) | `panel` on a card, `bare` straight on the page. A slide can differ with `"frame"` in its `#set` |
| `opens` | `light` or `dark`. light is the usual choice |

`fresh.py suggest` offers four combinations far from recent decks. `fresh.py check` fails a design with fewer than five differences from any of the last six.

## The rest is what people notice
Those keys change the furniture. These make it a new design, so decide each one on purpose:
- **The drawing style.** Flat colour, fine outline, cut paper, blueprint, solid 3D, print with a visible grid, big type. Pick one, hold it through the deck, and don't use the last deck's.
- **The surface.** What do things sit on: a desk, a wall, a floor in perspective, nothing at all? How do objects show they're in front: a shadow, an outline, an overlap, a change of tone?
- **The movement.** Weighty and slow, quick and exact, mechanical, like paper, like liquid? Choose one or two eases and use them everywhere.
- **The type.** The sizes, the space round the words, how far big numbers go. Set them in `design.css`.
- **The ground.** Draw one from the subject in `ground.js` when it helps: contour lines, a sound level, a floor plan. Keep it quiet and cheap.
- **The colour balance.** Same brand, different proportions: mostly white with one strong blue thing, or a slide or two where the accent fills the screen.

Shared parts (this deck's window, page, person or tag) go in `src/helpers.js`. Write them new. Two decks that both show an email should show it in clearly different ways.

**Shades of a brand colour.** For the side of a key or the edge of a card, mix one: `E.mixHex(C.accent, C.hi, .25)` in a drawing, `color-mix(in oklab, var(--accent) 70%, var(--hi))` in CSS. Then it changes with the theme.

**Buttons.** `.btn` is also used in the top bar. To restyle only the slides' buttons, write `main .btn`.

**One slide in a solid colour.** A slide where the accent fills the screen is a strong change of pace. The bar and progress lie on top of it, so turn them too: `<html>` carries `data-here="<slide id>"`, so `[data-here=mind] #top{--hi:#fff;--text:#fff;--muted:#fff}` changes them for that slide only. Swap the logo the same way (`.lg-light`, `.lg-dark`).

## Taste
- Fewer, larger things. One hero for each slide, with support around it.
- Line things up. Check that text in a box is centred by looking at it, not by the numbers.
- One accent colour does the pointing. If everything is blue, nothing is.
- Space is fine; an empty panel isn't. Leave room round the hero, but don't draw a big box and put little in it.
- Contrast: body words 4.5:1 or better in both themes. The tokens pass; colours you type in might not.
- Soft, close shadows, or none. No glows.

## Both themes
Every scene is drawn once, with tokens that change by themselves (BUILD.md). Look at both. What usually goes wrong in dark: a product window in its own real colours glares, a dark logo vanishes, and shadows stop separating things, so use an edge or a lighter surface.

## A brand
`new.py` takes `example`, the name of a folder in `brands/`, or a path to one. A brand folder holds `light.json` and `dark.json` (or one `brand.json`, and the other theme is made from it), the logo files and `fonts/`. Copy `brands/example/` for the format. Make the folder first, then give its path to `new.py`, which copies it into the deck. A client you'll work for again goes in the skill's `brands/<name>`; a one-off can sit in the project's folder. The colours need only `ground`, `text` and `accent`.
- Take the colours, fonts and logo from the client's guidelines or live site. Never guess.
- Set `logo.file` in each theme to a version that can be seen on it. `functions.py b` fails a logo that can't.
- Put the font files (.woff2 is smallest; .ttf and .otf work) in `fonts/` and list them under `fonts.files`, or the deck needs the internet.
