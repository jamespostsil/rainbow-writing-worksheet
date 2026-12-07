---
name: rainbow-writing-worksheet
description: >
  Generate printable "rainbow writing" alphabet worksheets for young children:
  one giant hollow capital letter per 8.5x11 page with numbered dotted
  stroke-order guides, a rainbow the child colors one band of after each
  tracing pass, and a friendly line-art picture of something starting with
  that letter. Also numbers 0-10, each with its own cartoon character and
  that many things to count. Use when someone asks for rainbow writing,
  letter or number tracing pages, alphabet tracing, or letter/number
  formation practice sheets for preschool/kindergarten, for the whole
  alphabet, a few letters, or numbers.
---

# Rainbow writing worksheets

Each page: a giant hollow capital, numbered dotted strokes showing how to
form it (in standard manuscript order), a "Say it:" cue the child speaks
while writing, a six-band rainbow with a cloud to color one band per pass,
and a picture + "A is for Apple" caption. Name line and "N of M" page
numbers.

## Run it

```bash
python <SKILL_DIR>/scripts/make_rainbow.py --letters ABCDE --out rainbow-writing.pdf
```

`--letters` defaults to A-Z. `--title` replaces the heading on every page
(by default it is "Rainbow writing" in each page's language).

## The whole alphabet on one page

```bash
python <SKILL_DIR>/scripts/make_alphabet_page.py --out rainbow-letter-alphabet.pdf
python <SKILL_DIR>/scripts/make_alphabet_page.py --case lower --out rainbow-lowercase-alphabet.pdf
python <SKILL_DIR>/scripts/make_alphabet_page.py --case both --out rainbow-alphabet-front-and-back.pdf
```

`--case both` puts capitals on page 1 and lowercase on page 2, to print
front and back.

All 26 letters, hollow, in rows packed by each letter's real width (the
row with narrow I and J takes six, so no letter sits alone), each with small
dotted strokes and arrows but **no number badges** (at this size they hid
the letters). Title "Rainbow Letter Alphabet" / "Rainbow Lowercase
Alphabet" in Chewy (a rounded font) as a black outline to color. Bottom:
the A and Z characters (lowercase: a and z) in black, with a cartoon
rainbow between them (`assets/pictures/rainbow.png`, Canva, same style).
No guide lines on the lowercase page (James preferred it clean). Both
titles use the same font size; the longer lowercase title runs wider.
James's choices: title and characters true black, no little rainbows by
the title, no number badges, "following the arrows" in the instructions.
Arrowheads: filled, a little smaller, and each stroke stops about one dot
short of its end, so arrows don't touch the outline or each other (Y's
middle). Open line arrows were hard to spot on the small lowercase.

Numbers: `--numbers 0-10` (or a list, `--numbers 3,5,10`). With only
`--numbers`, no letters are made; give both to mix them in one PDF.

Needs `reportlab fonttools numpy pillow opencv-python scikit-image`
(and `pypdfium2` to render pages for review). All fonts are bundled.

The script prints one line per page. Anything but `ok` is a layout problem —
fix it before handing the file over.

## Review before handing it over

The generator checks every page for the problems found so far; that is a
floor, not the review. Do both:

1. `python <SKILL_DIR>/scripts/verify.py <letters>`: for every stroke, how
   far the dotted path sits from the middle of the stroke, whether each END
   sits on the middle of the cut it ends on (not in a corner), any point
   outside the letter, and any place the path doubles back. Run it from a
   scratch folder: it writes overlay sheets (`verify_sheet_*.png`). Every
   flag is either listed with its reason in `scripts/verify_expected.txt` or
   printed as `NEW` (and the script exits 1). **It passes only with 0 NEW.**
   Never add a flag to that list because a similar letter has one: Ž's
   caron "looked like V's tip" and was a real bug. After changing shared
   code, run it on every letter, A-Z and the marked ones.
   When the review finds a bug the checker missed, add a check that fails
   on the old code before fixing it (ADDING-LETTERS.md, Step 3).
2. Render every page and look at each one **as if you'd never seen it** —
   zoomed in on anything that looks slightly off. If a render looks a bit
   wrong, it is wrong: find out why rather than explaining it away.
3. Render at 3x and crop **every mark and every stroke end**. Ask of each
   end "is this the middle of the cut?" A corner ending looks fine at page
   size; the tilde bug only showed zoomed in.

Every page is in its letter's language (`PAGE_TEXT` in make_rainbow.py:
title, Name, instructions, Say it, caption, page number). The non-English
phrases are first drafts: say so when handing pages over.

## What the pages must get right

- **Nothing scary for young kids** — no jack-o-lanterns, zipper-mouth faces,
  skeletons, X-rays. X is a hand-drawn xylophone for that reason.
- **Pictures are plain single-line drawings** (OpenMoji black). Never stroke
  a filled emoji's outline — it doubles every line.
- **Dotted guides ride the middle of each stroke**, measured off the real
  glyph (`scripts/letterform.py`), never modelled as ellipses. Where two
  strokes run along the same bar (B's waist) each gets its own lane.
- **Stroke order is standard manuscript**, matching the "Say it" cue.
- **Strokes that end in a flat cut (S, G, J) start/finish on the middle of
  the cut, square to it.** Near a flat end the ridge forks toward the
  corners, so the traced path drifts; the last stretch is rebuilt from the
  centre of the ink on each row back from the cut (`ridge_route(...,
  head/tail="face-down"/"face-up")`).
- **Corners stay corners.** G goes up its right side and turns *sharply*
  along the bar; don't let smoothing round it off.
- **Arrowheads aim along the last ~10pt of their stroke, measured by
  length.** Aiming "a few points back" by count breaks on M, V, W, whose
  zigzags are stored as only 3-5 corners — the arrows swung sideways.
- **Badges have comfortable room**: each slides along its own stroke until
  clear of other badges, other strokes' dotted lines, and arrowheads. On a
  closed loop (O, Q) the badge sits on the start point itself.
- **Text is normal weight.** The hollow letter uses PDF text render mode 1;
  it is reset inside that same text object, or every later string on the
  page comes out outlined.
- **Letters share one cap height**, except Q (tail below the baseline), W
  (too wide), and letters with marks (Ñ, Ç, Ü, Å, Ž, É), which are shrunk only as far
  as they must be.
- **Marks are their own strokes, after the base letter**: Ñ's tilde left to
  right, Ç's hook from where it leaves the C, Ü's dots as numbered taps with
  no arrow ("dot" strokes).

## Numbers (0-10)

- **Same page, one difference:** instead of "A is for Apple", the corner
  strip shows the number's own cartoon character with that many things to
  count beside it, captioned "three ducks". 0 shows its character alone,
  captioned "zero".
- **Characters** are Canva line drawings in `assets/pictures/numbers/<n>.png`
  (prompt in `assets/pictures/README.md`). A number without one still
  works: its things fill the strip, and the script prints which are
  missing. They are pasted as images, tinted to the page's line grey;
  tracing them to lines dropped their faces.
- **Every number is the same size** on one baseline; 10 is one piece
  (its 1 and 0 measured separately and moved into place).
- **Strokes:** standard preschool print order. One stroke where the pen
  doesn't lift (2, 3, 6, 7, 8), two where it does (4, 5, 9, 10). 3 goes
  in along its middle bar and back out, the two lines meeting in a point
  (not a round turn); 8 crosses itself in an X at the waist; 6 stops where
  its loop meets its own side; 9 is "circle back, then down" like
  lowercase a; 5 goes straight down, then turns sharply onto the belly.
- **Curves through thick joins stay smooth** (6, 9, 5's belly): they run
  half a stroke in from the outside edge, not along the middle of the
  ink, which dents inward where two strokes merge. Look for dents and
  bends on every number at 3x; the checker doesn't catch them.
- **Things to count** and cues are in the `LETTERS` table (keys "0" to
  "10"): `(OpenMoji codepoint, how many)`. Pick things that are easy to
  count apart at about half an inch: simple outlines, no fine detail.
- Check them with `verify.py "0,1,2,3,4,5,6,7,8,9,10"` (commas keep 10
  whole).

## Changing things

- Keywords, pictures, and cues live in the `LETTERS` table at the top of
  `make_rainbow.py`. A picture is an OpenMoji codepoint, or the name of a
  drawing function (like `xylophone`). Check a new picture renders as clean
  line art and is friendly before using it; keep short-vowel words for
  vowels (Apple, Egg, Umbrella).
- Stroke paths live in `strokes_for()` in `letterform.py`, one branch per
  letter. After changing one, run `verify.py` for that letter and look at the
  overlay.
- **To add a letter, follow `ADDING-LETTERS.md`** (in this folder): the
  toolkit, letters with marks, how to read the checker, and the traps.
- Besides A-Z, the table has Ñ Ç Ü Å Ø Ž Ł É. They are not in the default
  alphabet: pass them in `--letters`. Letters not in the table are skipped,
  and the script prints which.
- Poppins lacks many African letters (Ŋ, Ɛ, Ɔ, Ɓ, Ɗ...). `Glyph()` refuses a
  letter the font doesn't have; supporting one means changing the font,
  which means re-checking every letter (see ADDING-LETTERS.md).
- On Windows set `PYTHONIOENCODING=utf-8`, or printing Ñ crashes the script.
- Lowercase: all 26 are built (`--letters abc` keeps them lowercase), with
  top/dashed-middle/baseline guide lines and one shared size; g j p q y
  hang below the baseline.
