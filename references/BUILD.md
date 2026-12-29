# Building the slides

## A deck's folder
```
<deck>/index.html                 the finished deck, one offline file
<deck>/_build/src/deck.json       title, groups [["a","The start"], ...], mono (one-colour logos that follow the theme), words (button words in another language)
                 design.json      DESIGN.md
                 design.css       this deck's own styles
                 helpers.js       this deck's own drawing parts, shared by its slides
                 ground.js        the page behind the slides, for "ground": "own"
                 plan.json        SCENES.md
                 a.txt, b.txt     the slides, in file order, then in order inside each file
                 allow.json       faults that are really fine: [["slide", "start of the message", "why"]]
          _build/assets/          logos and pictures, used by file name without the ending
          _build/brand/           light.json, dark.json, logos, fonts
          _build/source/          words.txt, notes.json
          _build/checks.py        tests for this deck's own controls
          _build/kit/             this deck's copy of the tools
```
Write these files with a file-writing tool. A shell here-document can eat backslashes and quotes.

## A slide
```
@@ prices
a
Pricing
Two of these prices are out of date
out of date
Check a price against the live page before it goes into a quote.
#set
{ "layout": "left", "presses": 2 }
#ctl
{seg view 2}
#extra
{ "view": ["The quote", "The live page"], "rows": [["Starter", "40"], ["Team", "95"]] }
#notes
{ "time": "3 min", "from": 7, "do": ["Press Enter to open the live page."] }
#css
#prices .h { max-width: 9em; }
#js
// The quote lies on the page; the live page slides over it and the two old prices don't match.
...
```
After `@@ id` come five lines: group, label, headline, accent phrase (exactly as in the headline), body. The label, phrase or body can be an empty line. Ids are lower-case letters and numbers.

| Block | What it holds |
|---|---|
| `#set` | `layout`, `size` [w, h], `frame`, `at`, `big` (a larger headline), `presses` (how many times Enter has something new; the picture test presses that many), `wait` (extra seconds before each picture, for a scene that takes longer than two to play) |
| `#ctl` | controls under the words. `{seg key n}` makes a row of n buttons and `{pick key n}` a list of n; their words come from `extra.key`. Or write HTML: `<div class="row" data-r><button class="btn" id="prices-go"></button></div>` with `data-c="extra.go"` for the words |
| `#over` | HTML on top of the drawing, for real text boxes. Place it with `left:calc(var(--x0) + var(--u) * 120); top:calc(var(--y0) + var(--u) * 80)`. `--u` is one drawing unit, in every layout |
| `#stage` | replaces the drawing's box: for a WebGL canvas or a slide made of HTML |
| `#section` | replaces the whole slide |
| `#extra` | every word the drawing uses. Read with `T('rows.0.1')`, live, so an edit on the page shows at once |
| `#notes` | WORDS.md |
| `#css` | styles; every rule must contain `#id` |
| `#js` | the scene. Its first line must be a `//` sentence saying what the room sees happen: the ledger keeps it |

| Layout | Where things go | Drawing size |
|---|---|---|
| `right` (default), `left` | the drawing on that side, words on the other | 900 x 760 |
| `top`, `under` | words above, or below, a wide drawing | 1640 x 620 |
| `half`, `half-left` | the drawing fills that side to the edges | 1080 x 1000, cropped to fit |
| `full` | the drawing fills the screen, the words lie on it. `at`: `tl tr l r bl br c` | 1920 x 1080, cropped to fit |

In a cropped layout, `s.see` is the part of the drawing that's on screen, and `L.zone(ID)` is the box the words take. Place things from those, keep words 90 units from the edges, and don't put drawn words behind the slide's own. To line a drawing up with the headline, start it at `L.zone(ID).x`.

## A scene
```js
// One sentence about what happens.
let on = 0; L.pick(ID, '#' + ID + '-seg', i => { on = i; });
L.stage(ID, (c, t, K, s) => {
  const k = K('open', on), inn = E.rise(t, .3);
  // draw from the back to the front, every value from t or K
});
```
Each scene runs in its own function with `ID`, `T(key)` and `C` (the colours) ready.
- `c` is the canvas, in the drawing's own units (`s.DW` x `s.DH`). `t` is seconds since the slide came in, so arrivals replay each time.
- `K('name', target, speed = 8)` glides to its target. Drive every change with it and nothing ever jumps. `K.set('name', v)` jumps on purpose.
- Draw everything again on every frame from `t`, `K` and your own state. Don't keep timers.

### Making it work: L
| Call | What it does |
|---|---|
| `L.pick(ID, sel, i => ...)` | buttons; Enter presses the next, and it goes back to the first after you leave |
| `const st = L.steps(ID, n, { go, words, on })` | Enter walks through n steps and starts again. `go` is a button that does the same, and `words: 'go'` gives it the words `extra.go[step]`, so it always says what happens next. `st.i` is the step, `st.te(i)` seconds since step i (or -1). Put `st.t = t` first in draw and pass `{ show: st.show }` |
| `L.next[ID] = () => ...` | your own Enter |
| `L.keys[ID] = n => ...` | the number keys 1 to 9, for votes |
| `L.stage(ID, draw, { show, grab, drag, drop, cursor, clear })` | `grab(p)` says if a drag can start at p; `drag(p, first)` runs as it moves. **Leave the thing where it was dropped.** `clear` stops the panel colour being painted |
| `L.hit({x, y, w, h}, fn)` | call it in draw: makes that place clickable, and is true while the pointer is over it |
| `L.leave(ID, fn)` | runs once the slide is off the screen: put things back here. Don't reset clocks, votes or typed words |
| `L.clock(ID, [mins])` | a clock that keeps time on other slides. `.s()` seconds left, `.txt()`, `.jump(i)`; buttons `#id-go` and `#id-rs`. Draw its face yourself |
| `L.copy('#sel', () => text)` | a copy button that also works when the clipboard is blocked |
| `L.lean()` | call `lean(dt)` in draw for the mouse, eased, -0.5 to 0.5 |
| `L.gl(canvas)`, `L.m4` | WebGL2 and the 3D sums. `L.gl` returns null without WebGL: draw a flat version then |

### Drawing: L and E
| Call | |
|---|---|
| `L.tx(c, s, x, y, size, col, a, weight, align)` | one line, y at its middle |
| `L.p(c, s, x, y, size, maxW, col, a, weight, lead, align)` | wrapped words |
| `L.h(c, s, x, y, size, maxW, col, a, align, lead)` | a headline in the brand's type, y at its top; returns its height |
| `L.rich(c, [{ s, col, w, hl, strike, a }], x, y, { size, maxW, lead, k, caret })` | words with parts marked (`hl` 0 to 1), struck out (`strike`), or typed on (`k`) |
| `L.box`, `L.edge` `(c, x, y, w, h, r, col, a)` | a filled shape, an outline |
| `L.card(c, {x, y, w, h, r}, a, { fill, lift, edge })` | a surface with a soft shadow |
| `L.clip(c, x, y, w, h, r)` | clips; put `c.save()` before and `c.restore()` after |
| `L.icon(c, name, x, y, size, a, tint)` | a logo or picture from `assets/` in a box |
| `L.pic(key, w, h, q, g => ...)` | draws something heavy once and returns it as a bitmap for `c.drawImage`. Drawn again when the theme or words change |
| `L.fitAll(c, [words], size, maxW)`, `E.fit(c, s, size, maxW, weight, font)` | the largest size that fits |
| `E.tw(c, s, size, weight, font)`, `E.wrap(c, s, size, maxW, weight, font)` | a width, a list of lines |
| `E.rr(c, x, y, w, h, r)` | a rounded path to fill or stroke |
| `E.chartLine`, `E.chartArea`, `E.grid`, `E.monoTangents` | smooth charts |
| `E.cursor`, `E.tick`, `E.cross`, `E.ring` | a pointer, a tick, a cross, a focus outline |
| `E.clamp`, `E.lerp`, `E.prog(t, a, b)`, `E.smooth(a, b, x)`, `E.rise(t, at, length)` | sums for timing |
| `E.outExpo`, `E.inOut`, `E.soft`, `E.spring(k)`, `E.bezier(...)` | eases, 0 to 1 |
| `E.mixHex(a, b, k)`, `E.colA(col, a)`, `E.mulberry32(seed)` | colours, and chance that's the same each time |
| `E.num`, `E.money`, `E.pct`, `E.short` | figures in the brand's language and currency |

Colours, `C`: `ground` the page, `s1 s2 s3` surfaces, `line line2 line3` edges, `hi text muted dim` words from strong to faint, `accent` for fills, `accentInk` for words in the accent, `onAccent` for words on it. `L.paper()` is a sheet lying on a stage and `L.wash(k)` that sheet tinted. `E.DARK` says which theme is on. Use these, not typed colours, except for a real product's or customer's own colour.

## Drawing real things well
- **Start with the anatomy.** List the parts of the real thing before drawing it. An inbox has a sender, a time, a subject, a preview, unread weight, a selected row and a scrollbar. Three grey bars isn't an inbox.
- **Write every word** in `#extra`, and size the type first. In a 900-wide drawing, reading words are 17 to 24 units and nothing goes under 14.
- **Use the official logo and the product's real vocabulary**, drawn in this deck's style. Don't copy a screen pixel by pixel, and don't add features it hasn't got.
- **Put things in front and behind.** Overlap, scale and a soft shadow do more than another border.
- **People** are simple, varied and doing something. Never a row of the same icon.
- **Let work look like work:** typing with a caret, a pointer that goes to the button before the button changes, rows that arrive one after another, 60 to 90 thousandths of a second apart.

## Movement
- Arrive in under a second and a half, then settle. The scene must make sense if the presenter talks over it for a minute.
- While waiting, something small and sensible keeps going. `shoot.py` reports `still` if nothing does.
- The presenter can press Enter at any moment, twice in a row, or leave halfway. Nothing may break.
- Show cause and effect: the thing pressed moves first, and what it changes follows.

## Keeping it smooth
Aim for 60 frames a second at 1920 x 1080, never under 45.
- No `shadowBlur` or `filter` on things that repeat. Use `L.card` for a few surfaces, or `L.pic` to draw it once.
- Logos go through `L.icon`, which keeps a bitmap. Drawing an SVG on every frame took one slide from 60 to 31.
- Hundreds of objects: draw each kind once with `L.pic`, then `drawImage`. Thousands: WebGL, instanced.
- Don't measure or wrap long words on every frame if they don't change.

## Traps we've fallen into
- A handle that returns to a default when released. Store its place.
- Something focused off-screen: the browser scrolls to it and the deck changes slide. Use `focus({ preventScroll: true })`.
- Typing on a slide: put it in an `input`, `textarea` or `contenteditable`, and the deck's keys leave it alone. Escape leaves the box; say so in the notes. Show pasted words as text, never as HTML.
- `</script` inside a string is made safe by the build, but don't split a script to include one.
- An element id the page already uses (`top`, `bottom`, `count`, `edit`). Start every id with the slide's.
- A style in `#css` without the slide's id changes the whole deck. The build stops it.
- Numbers that change width jump about as they count: draw them aligned right, or centred.
- Text on a gradient or picture: check its contrast at the worst place.

## Building
```
python _build/kit/scripts/build.py                       the whole deck
python _build/kit/scripts/build.py --only id,id          just those, to _build/test.html
python _build/kit/scripts/shoot.py 1920 1080 light _build/shots/try id,id --page _build/test.html
```
