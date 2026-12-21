# Fonts (R6)

Bundled from Google Fonts. The renderer uses them when present and falls back to system fonts otherwise.

| Role | File | Family | Licence |
| --- | --- | --- | --- |
| display (cities, prices) | `BigShouldersDisplay-Bold.ttf` | Big Shoulders Display | SIL OFL 1.1, `OFL-BigShouldersDisplay.txt` |
| body | `Archivo-Regular.ttf` | Archivo | SIL OFL 1.1, `OFL-Archivo.txt` |
| body bold | `Archivo-Bold.ttf` | Archivo | SIL OFL 1.1, `OFL-Archivo.txt` |

Keep each family's OFL file next to the fonts.

## Even stroke widths

The panel has no grey, so text is drawn with no anti-aliasing and every stroke is a whole number of pixels. At
some sizes the font's hinting makes capitals thicker than lowercase, or a `1` thinner than an `H`. `even_sizes.json`
lists, for each role, the sizes where every letter (and, in the second list, every digit) has the same stem width.
`fonts.fit()` and `fonts.snap()` use only those sizes, and the poster's small text uses Archivo Bold because regular
has no even size between 13 and 19. After changing a font file or Pillow's major version, regenerate the table:

```bash
python -m traveldreamer.fontsizes          # rewrites even_sizes.json (a test fails if it is out of date)
python -m traveldreamer.fontsizes --show   # every size's stem and bar widths
```
