# Testing and looking

## 1. The deck's own checks
Every control special to this deck gets a test in `_build/checks.py`, and so does every sum. `presenter.py` works the deck like a person: it presses keys, clicks, drags, and reads what's drawn.
```python
import sys; from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent / 'kit/scripts')); from presenter import run
def a(d):
    d.go('prices'); d.ok('opens on the quote', '40' in d.words()); d.enter(); d.soon('Enter shows the live page', '45')
    d.drag((450, 380), (700, 380)); d.wait(1500); d.ok('the handle stays where it is left', d.js("L.stages.prices.K.m.split") > .7)
def b(d): d.go('list'); d.ok('copies all six lines', len(d.copied('#list-copy').splitlines()) == 6)
run(a=a, b=b)
```
Calls: `go(id)`, `enter(n)`, `words()` (in the order they're drawn, not the order they're read, so test for short pieces), `soon(name, words)`, `click(x, y)` and `drag((x, y), (x, y))` in the drawing's units, `press(selector)`, `copied(selector)`, `js(code)`, `ok(name, true or false, what it was)`. Split a long file into parts (a, b, c) so they run side by side. Test leaving halfway, coming back, and pressing twice quickly.

## 2. All the tests
```
python _build/kit/scripts/check.py              everything
python _build/kit/scripts/check.py tests        no pictures
python _build/kit/scripts/check.py pictures     only the pictures and their faults
```
It runs five browsers at a time. It takes one to five minutes, so run it in the background and look at pictures meanwhile. Run nothing heavy beside it: a busy computer slows the scenes and gives false failures. While you're building, shoot only the slides you changed.

What `shoot.py` says, and what to do:

| It says | It means | Usual fix |
|---|---|---|
| `collide` | two pieces of text overlap | move one, or fade the back one fully. One card lying over another on purpose goes in `allow.json` |
| `faint` | words that can hardly be told from what's behind them, or that something covers | more contrast, or fade them out fully |
| `edge` | text runs out of the drawing | `E.fit`, or wrap it |
| `bars` | something is under the bar or the progress | move it in, with `s.see` |
| `small` | under 11 pixels at that size | bigger type, fewer words |
| `empty` | more than a third of the picture is one flat area | a bigger subject, or a tighter drawing `size` |
| `still` | nothing moves while it waits | something that would really be moving |
| `dead` | Enter changes almost nothing | a bigger change, or fix `presses` |
| `off the screen` | words don't fit at this size | shorten, or a smaller size in `#css` |

`empty`, `still` and `dead` are there to make you look. Bare layouts and real space can be right. Put a good reason in `allow.json`, never a wish to be finished.

## 3. Look at every slide
```
python _build/kit/scripts/sheet.py _build/shots/1920_light
```
Two pictures to a sheet, 1760 wide. **Open every sheet, for all three sizes.** 1440 x 900 is a different shape, so its faults are its own: the trial deck's worst one was only there. At smaller sizes on the page, faults can't be seen.

Mark each slide with the nine questions in STANDARD.md. Then put all the first states on one page (`sheet.py <folder> 30 5 380`) and look at the deck as a whole: do any two slides look like the same slide? Does the page look like an earlier deck?

Look for what tests can't see: button words that don't match what happens next, a shape cut off by the edge of its drawing, letters drawn backwards on something turned round in 3D, a crooked line-up, a label that isn't centred, an ugly wrap, a logo too small for its box, a scene that's correct and dull.

## 4. Smoothness and staying power
Run these alone, after everything else has finished:
```
python _build/kit/scripts/fps.py                 frames a second, slowest first
python _build/kit/scripts/soak.py                a minute of presenting by itself; 240 for a talk over an hour
```

## 5. After the last change
A change after testing means testing again: at least `check.py` and the pictures of what changed. Then open the finished `index.html` from where it will be used. If it's copied to a server or a stick, open that copy.

Tell the user what was tested and what wasn't. The scripts use Chromium on this computer. They can't tell you how it looks on a projector.

## False alarms we've had
- A click test that runs while the page is still scrolling. Wait after `go`.
- Low frame rates while a film was rendering on the same computer.
- "Page crashed" from the shell's `timeout` stopping the browser. Don't wrap these scripts in it.
