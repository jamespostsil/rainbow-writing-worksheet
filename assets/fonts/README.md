# Fonts

All fonts here may be redistributed, so they are committed and the skill
works on a fresh machine with nothing to download.

## OpenMoji-black-glyf.ttf — the pictures

OpenMoji by HfG Schwäbisch Gmünd, **CC BY-SA 4.0**
(https://openmoji.org, https://creativecommons.org/licenses/by-sa/4.0/).

The *black* variant is used because its glyphs are drawn as single-line art,
which prints in black and white and can be colored in. (Filled emoji fonts
such as Noto Emoji look like silhouettes, and stroking their outlines doubles
every line.)

**Attribution:** worksheets used at home or in a class need nothing extra.
If the sheets are shared publicly or sold, credit "Pictures: OpenMoji, CC
BY-SA 4.0" on the sheet or in the listing.

Source: `openmoji-font.zip` from
https://github.com/hfg-gmuend/openmoji/releases

## Chewy — the one-page alphabet's title

Chewy Regular by Sideshow, **Apache License 2.0** (`Apache-2.0-Chewy.txt`),
from Google Fonts (github.com/google/fonts, apache/chewy). A rounded,
bubbly display font, drawn as a black outline the child can color. Only
the title of `make_alphabet_page.py` uses it. (Fredoka and Baloo 2 were
tried too: their letters overlap inside the font, which drew stray lines
in outline mode.)

## Poppins — the letters and all text

Poppins Regular / SemiBold / Bold, SIL Open Font License.
The giant hollow letters are Poppins Bold. `scripts/letterform.py` measures
this exact file, so swapping fonts means re-checking every letter's strokes.
