# live-deck

A Claude Code skill for making live presentations. Every slide is a working scene drawn in JavaScript, worked out from what its words say. The presenter presses Enter or drags something, and the slide shows the idea happening. A finished deck is one HTML file.

**Early version.** It has been tried from start to finish on one new deck, and that deck passed every test. Expect changes.

## Why it's different
The skill has no templates for pictures or animations. It holds a method, drawing tools and tests. It also keeps a record of the decks you make, and `fresh.py` fails a new deck if its page design, scenes or code are too close to an earlier one.

## Install
You need Python 3.10 or later, plus two packages for the tests:
```
git clone https://github.com/GoodLadTom/live-deck ~/.claude/skills/live-deck
pip install playwright pillow
playwright install chromium
```
Then ask Claude Code for a presentation, or type `/live-deck`.

## In a finished deck
| Key | What it does |
|---|---|
| Down, Up | next slide, last slide |
| Enter | works the slide |
| T | light or dark |
| S | speaker notes in a second window |
| E | edit the words, then save a copy |
| F | full screen |

## Your brand
Copy `brands/example`, then change the colours, fonts and logo. `references/DESIGN.md` explains the format.

## Credits
Inter and Inter Tight are included under the SIL Open Font License 1.1. The logos in `logos/` belong to their owners and are there so a slide can show the real product. This project isn't connected to any of those companies.
