# E1274 — The two disputed spaces remain unresolved in the images

## Plain language

We examined two lines where ZL and IT record the same glyphs
and disagree about one space. On f24v ZL records the extra
space. On f43r IT does. Each disputed spot was compared with
one place where both transcriptions record a space and one
where neither does. Both lines could be located from their
glyph sequences and surrounding rows.

On f24v the disputed gap looks closer to the agreed nonspace.
Our estimated gap was 10 pixels, compared with 9 for the
agreed nonspace and 25 for the agreed space. That puts the
estimate three pixels below the cutoff, a difference too
small to trust given the thin and indistinct ink edges. On
f43r the disputed gap appears visible, but neighboring strokes
overlap at the agreed nonspace. This leaves the comparison
without a usable local control. Neither case settles the
dispute, and two cases could not tell us which transcription
is generally better.

## Evidence and limits

Freeze `ea0577dced`. `UNASSESSABLE_PHYSICAL_PANEL`.
The audit reproduced the source identities, exact crop pixels,
control indices, and nominal measurements. It did not provide
a second visual judgment. The observer knew the readings and
the places to check. Bounds are visual estimates in the second
crop, with a conservative edge-sensitivity judgment for f24v.
These images support neither a definite correction nor a
lexical boundary claim. No intermediate breakthrough follows.

| Locus | Extra cut | Agreed cut | Agreed noncut | Disputed | Disposition |
| --- | --- | ---: | ---: | ---: | --- |
| f24v.9 | ZL | 25 px | 9 px | 10 px | Unresolved edge sensitivity |
| f43r.2 | IT | 20 px | Unresolved | 8 px | Unresolved control overlap |

Yale University Library, Cipher manuscript (Voynich manuscript),
Beinecke MS 408. Two exact original JPEG requests succeeded
without redirect, 4,988,936 bytes total. Six bounded views were
used. Local originals, navigation images and exact crops are
retained under `data/images/E1274/` with their hashes in the
request and crop receipts. The protocol records earlier
documentary and text exposure. Small unidentified border
fragments were incidental and remain outside the analysis.
[f24v original](https://collections.library.yale.edu/iiif/2/1006121/full/full/0/default.jpg)
[f43r original](https://collections.library.yale.edu/iiif/2/1006158/full/full/0/default.jpg)

The two frame passes, two requests and six views are closed.
Next, test the prediction of an extra cut versus its omission
with both alternatives in one probability distribution. E1237
conditioned each mask on its own count. A common count law
would make the probabilities comparable on the same glyph
string. The result can characterize model behavior without
using these uncertain images as target labels. See
[protocol](../experiments/E1274_SINGLE_CUT_PHYSICAL_PROTOCOL.md)
and closure.
The [technical replay code](../tools/audit_E1274.py) records
the reproducible checks on the retained local files.
