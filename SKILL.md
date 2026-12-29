---
name: live-deck
description: Build a one-off live presentation where every slide is a working scene drawn in JavaScript, invented from what its words say, with a light and dark button, speaker notes and on-page editing, in one offline HTML file. The skill holds the method, the tools and the tests, and no pictures, so every deck gets a new design and new animations, and a check fails any deck that repeats an earlier one. Use for /live-deck, "make a live presentation", "remake this deck properly", training sessions, talks, workshops, keynotes and important pitches in any brand. Not for PowerPoint or PDF files, or videos.
---

# live-deck

Two things matter equally:
- **The level is always the same.** Each slide is a scene that makes its sentence true in front of the room, full of real things, and the presenter can work it.
- **The look is never the same.** The skill ships no windows, charts, characters or animations. You invent and draw them for this deck. `scripts/fresh.py` remembers every past deck and fails yours if it repeats one.

## Done means
1. Every slide shows its idea happening. You could cover the headline and still get the point.
2. Every slide has one thing to work with Enter, and it shows something new.
3. The pictures are populated with the deck's own words, names and figures, and the figures agree from slide to slide.
4. The opening slide gets a reaction, and it's an idea nobody has seen from us before.
5. `check.py` passes, including `fresh.py`, in both themes at three screen sizes.
6. You have looked at every slide at full size, before and after Enter, and fixed every weak one.
7. The words are the client's, or are true and sourced. Nothing is invented.

## The work, in order
Once the deck exists, run every script from the deck's own copy, `_build/kit/scripts/`, with the deck's folder as the current folder. `fresh.py` there still reads and writes the skill's record of past decks.

### 1. Read everything, then look at the bar
Read the whole source: words, speaker notes, linked files, spreadsheets. `scripts/source.py` takes the words and notes out of a .pptx, .docx, .html or .pdf. If you're remaking someone's deck, **take the words and nothing else**. Don't let its layouts, icons, colours or picture ideas in. Copying the old look is the most common way to fail.

Read [STANDARD.md](references/STANDARD.md) now: it says how full, how varied and how finished a deck must be, and what gets one rejected.

Ask the user only for what you can't find or decide: the audience, the length, or a missing file. Pick the rest yourself.

### 2. Start the deck
```
python ~/.claude/skills/live-deck/scripts/new.py "<deck folder>" "<title>" example --logos claude,teams --from "<source file>"
```
It puts a copy of the tools in `<deck>/_build/kit`, so the deck can always be rebuilt. Work goes in `_build/src`.

### 3. Choose the design and write the plan
Read [DESIGN.md](references/DESIGN.md) and [SCENES.md](references/SCENES.md).
- `python _build/kit/scripts/fresh.py suggest` gives four page designs far from the recent decks. Choose one that suits the subject and write `src/design.json`, then `src/design.css` for its own character.
- Write `src/plan.json`: the deck's world, its opening, and for every slide the scene, what the presenter presses, and the real things that fill it.
- `fresh.py plan` checks the plan is varied and shows the nearest earlier scenes. Change yours until it passes. Fixing a dull idea here costs a sentence; fixing it later costs a scene.

Give the user the plan in a few lines as you carry on. Don't wait for approval unless they asked to see it first.

### 4. Prove one slide, then build the rest
Read [BUILD.md](references/BUILD.md). Build the opening slide first and get it right at full size in both themes. It sets the drawing style, the type sizes and the shared parts in `src/helpers.js`. Then build the others to the same finish, a few at a time (`build.py --only id,id`).

For several decks at once, or one of more than about 15 slides, builders can work side by side after the opening is proven: see [HELPERS.md](references/HELPERS.md). For anything shorter, build it yourself.

Words, speaker notes and facts: [WORDS.md](references/WORDS.md).

### 5. Test it, then look at it
Read [TEST.md](references/TEST.md). Write `_build/checks.py` for this deck's own controls, then:
```
python _build/kit/scripts/check.py
```
Then make full-size sheets and look at every slide, first and last state. Expect to redo some. In the decks this skill came from, the tests passed on slides that were still weak, and only looking found them.

### 6. Hand over
- Give the full path of `index.html` in backticks, with a link beside it.
- Say how to run it: down arrow for the next slide, Enter works the slide, T changes light and dark, S opens the notes, E edits the words, F is full screen.
- List anything the user must check: a fact you couldn't confirm, something odd in the client's material, a test you didn't run.
- Run `fresh.py add "<their verdict, if there is one>"` once the deck is delivered, so the next one can't repeat it. If a verdict comes later, run it again with those words. If the verdict is a rule, add it to STANDARD.md.

Copying it elsewhere, publishing or sending needs the user's request.

## Rules that never bend
- **JavaScript scenes, never slideware.** No numbered circles on a line, icon rows, boxes of text, stock photos or generic infographics.
- **Never re-skin an earlier deck.** Read an old scene's code to see how finished it is or how a hard technique works, then close it and write your own.
- **Never invent facts, figures, quotes or features.** A made-up customer is fine for an example when it's clear that it's an example.
- **Real logos only,** from the official file, with a light and a dark version where one is needed.
- **No emojis, no em dashes, no slop words.** British English unless the brand's `locale` says otherwise.
- **The brand's colours and fonts,** from its tokens. Obey its `never` list.
- **Never edit the skill's `template/` for one deck.** Edit the deck's copy, and bring real fixes back to the skill.

## Files
| File | What it's for |
|---|---|
| `scripts/new.py` | starts a deck |
| `scripts/source.py` | reads words and notes out of someone's file |
| `scripts/fresh.py` | `suggest`, `used`, `plan`, `check`, `add`: keeps every deck new |
| `scripts/build.py` | makes `index.html` from `src/` |
| `scripts/check.py` | runs all the tests below at once |
| `scripts/shoot.py`, `sheet.py` | pictures of every state with faults listed, then sheets for looking at |
| `scripts/functions.py`, `presenter.py`, `words.py` | navigation, notes, editing and copying; your own checks; the words |
| `scripts/fps.py`, `soak.py` | smoothness, and a long run |
| `template/` | the page, the drawing kit (E), the slide machinery (P) and the working parts (L) |
| `brands/example/` | a plain brand in light and dark, to copy for your own |
| `logos/` | official product logos |
| `ledger/` | every past deck: its design, its scenes in words, and a fingerprint of its code |
