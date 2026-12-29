# Inventing the scenes

This is the part that decides whether the deck is superb. Give it real time before any code.

## From a sentence to a scene
For each slide:
1. **Write the claim in plain words.** What should the room believe after this slide that they didn't before?
2. **Ask what they'd have to see.** If you had the real thing in the room, what would you do with it to prove the point? Do that.
3. **Find the moment.** One change carries the slide: a number falls, two halves meet, a wrong line drops out, something hidden gets counted. Enter causes it.
4. **Fill it with this deck's things.** Name the document, the person, the figures and the product. "A chart goes up" isn't a scene.
5. **Think of three, keep the third.** The first idea is usually slideware, and the second is what we did last time. Write down three and take the one that could only belong to this sentence.

Worked through once (this scene is used, so don't repeat it): *"Check the count before you trust it."* The claim: a total can count the same person twice. What proves it: seeing the people. The moment: duplicates walk into each other and the total falls. Filled with: an export, 142 rows, 62 people, a company of 80. Enter merges them.

If a slide has no claim, such as an agenda, a break or a bio, use what's special about it: the parts of a session have lengths and contents, a break has a time that runs out, and a speaker has done particular things.

## Kinds of scene
`plan.json` gives each slide a `kind`, and the check wants variety: never the same kind twice in a row, at least six kinds in a deck of eight or more.

| Kind | What it is |
|---|---|
| `app` | a real app doing real work |
| `document` | a page, email or slide being written, marked or fixed |
| `data` | figures or a chart that recalculates |
| `place` | a map, room, building or shelf |
| `object` | a physical thing: a phone, a machine, a tool |
| `space` | 3D depth |
| `people` | a crowd, a team, seats |
| `time` | the day, the hour or the plan, with its real contents |
| `compare` | two states you move between |
| `sort` | ranking, filtering or grouping in front of you |
| `talk` | a conversation or a call |
| `build` | something assembling from its parts |
| `game` | the room votes, guesses or plays |
| `tool` | it really works: type, paste or drop something in |
| `type` | the words themselves are the picture |
| `sound` | a voice or a wave |
| `route` | something travelling through real stops |

These are families, not designs. Two `compare` scenes can have nothing else in common.

## The deck's world
Before the slides, decide the world they share, and take it from the subject: its materials, tools, paperwork and places. A deck for a shipping firm has manifests, tides, cranes and container codes. A deck about dictation has breath, speech and half-finished sentences. The world is why this deck can't look like the last one, so don't settle for "clean interface windows on a pale page".

Then write one line for each of these in `plan.json`:
- `subject`: what it's about, for whom
- `room`: who is watching, how big the screen is, how long it runs
- `world`: the things, materials and places it draws from
- `feeling`: how it should feel, in a few words
- `opening`: the first thing on screen, and what Enter does
- `why_new`: how this differs from the last few decks (look at `fresh.py used`)

## The opening and the ending
**The opening** fills the screen, moves on its own, leans or answers when the mouse moves, and does something big on Enter. It shows the whole promise of the deck in one picture. Real 3D is welcome (`L.gl` and `L.m4` are ready), and so is anything else that makes people look up: hundreds of real objects acting together, a room you travel through, one huge object taken apart. The words stay readable throughout, in space the scene leaves for them.

Run `fresh.py used` to see the openings you have already had.

**The ending** is a scene too, not a thank-you page. It should answer the opening: the same world, now settled, finished or opened up.

## Rhythm
- Follow a dense slide with a calm one. Follow a click-through with something that plays.
- Change the layout: words left, right, above, below, or on top of a full-screen scene. No more than two in a row alike.
- Use full-screen scenes for three to five moments in a long deck, not for everything.
- Give the room something to do every ten minutes or so: vote with a number key, answer in the chat, spot the mistake.
- Never build two slides from one drawing function with different words. If two slides want the same picture, merge them or rethink one.

## plan.json
```json
{ "subject": "...", "room": "...", "world": "...", "feeling": "...", "opening": "...", "why_new": "...",
  "slides": [
    { "id": "count", "kind": "people", "layout": "top",
      "scene": "What is on the picture and what happens to it, in one or two sentences.",
      "press": "What Enter or the drag does, and what it shows.",
      "stuff": "The real words, figures, files or people that fill it." } ] }
```
Run `fresh.py plan`. It lists the nearest earlier scene for each of yours. Its word match is rough, so read the pairs yourself: if the room would say "we've seen that one", change yours.
