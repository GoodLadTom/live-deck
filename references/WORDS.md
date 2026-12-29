# Words, notes and facts

## Remaking someone's deck
- `_build/source/words.txt` is the record. Every point in it appears in the new deck, in its order. Merge or split slides only when it clearly presents better, and tell the user which.
- Keep their sentences. Cut a long one to its core and move the rest to the notes. Small button words can be new. Don't add a claim.
- Fix a plain typo and mention it. If a fact looks wrong or two slides disagree, keep the author's version and tell the user.
- `words.py` lists each sentence and figure that isn't in the source. Read the list and have a reason for each one.

## Writing a deck from scratch
- Use facts the user gave you, facts in the files, or facts you can source. Collect them in `_build/source/words.txt` first, with where each came from. The same check then works.
- Read the words aloud. Cut anything a person would not say.

## On the slide
- **Headline:** 4 to 10 words that say the point, not the topic. "The total counts some people three times", not "Data quality".
- **Accent phrase:** 1 to 4 words taken exactly from the headline.
- **Body:** one or two short sentences, 40 words at most. Say what the picture can't. Leave it empty when the picture is enough.
- **Label:** two or three words, or the name of the part.
- **Words inside the drawing** are read, so write them properly: real emails, real rows, real replies. No "Lorem", no grey bars, no "Item 1".

## Example data
- Choose one made-up customer for the deck, unless the client has one. Give it a name, a few people, dates and a small set of figures, and write them down in one place.
- Work the figures out once. Totals, percentages and dates must agree on every slide. Check the sums in code (`checks.py`) when they come from a spreadsheet.
- Don't put a made-up figure beside a real company's name.

## Speaker notes
Each slide has `#notes`: `time`, `say` (what to say, in the speaker's words), `do` (which keys or clicks, and what will happen), `ask` (likely questions, with answers). Keep every line of the speaker's own notes with `"from": <slide number>`. Rewrite a `do` line only where the control has changed. The build warns about any of their lines you left out.

## Never in a deck or its file
Keys, passwords, private email addresses, internal prices, or a real person's private details. The file gets passed on, notes included.
