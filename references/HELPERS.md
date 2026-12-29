# Building with helpers

Helpers save time when each has its own deck. They cost a lot, so use them for several decks, or one of more than about 15 slides. Never for a short one.

## Before you call one
1. The plan passes `fresh.py plan` and **you** wrote it. A helper draws scenes; it doesn't choose the deck's ideas.
2. The opening slide is finished and looked at. It sets the drawing style.
3. `helpers.js`, `design.json` and `design.css` are settled, and only you change them from now on.

Use a fork when it can carry this conversation: the best results come from builders who have seen the earlier feedback. A fresh helper needs the whole brief below.

Give each one its own deck, or in one deck its own file (`b.txt`, `c.txt`) and its own slides. Two builders never touch the same file. Three at once is plenty for this computer. For one deck, each builder builds with `--only` and `--out _build/test_b.html`, and you do the whole build.

## The brief
```
You are the builder of <slides or deck> only. Work only in <folder>, file <b.txt>. Never touch <the other files, the originals>.
Don't edit template/, helpers.js or design.*; tell me if something is missing there.

Read first: ~/.claude/skills/live-deck/references/STANDARD.md, BUILD.md, and SCENES.md.
Then open <the opening slide's picture>: yours must belong beside it.

Source: <words.txt and the files, read whole>. Your slides in plan.json: <ids>. The scenes there are the starting point: if you see a better one, use it and tell me.
The customer in every example is <name>, with these figures: <list>. They must agree everywhere.

Every slide: its own scene from its own words, full of real things, one control that Enter works, nothing like its neighbours or any earlier deck.
Draw it new. Don't take code from an earlier deck.

Before you return: build with no problems; shoot your slides at 1920x1080 light, 1440x900 dark and 1280x720 light; open every picture at full size,
first and last state, and redo what's weak, small, clipped, empty or dull; words.py; your controls tested in checks_<b>.py.
Leave frame rates to me, but keep the drawing cheap.

Report in under 350 words: a line on each slide's scene, each check's result, what you couldn't check, and anything in the source that looks wrong.
```

## When they return
Don't take the report's word for it. Build the whole deck, run `check.py`, look at every slide yourself and mark it. Then look at the deck as one thing: helpers who can't see each other often make the same picture. Fix those yourself.
