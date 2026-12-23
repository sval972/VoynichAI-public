# E1898 - Spelling detects hidden space removal with an unseen source word

## In plain language

We deliberately joined two words from a historical edition,
one of which the model had never seen during fitting. We paired
each joined string with an intact word from the same page of
the same width. Both had the same number of possible cuts into
familiar words. We asked the models which candidate had lost a
space and where the cut belonged.

The spelling model identified the joined candidate about 90–91%
of the time. A model confined to familiar words was roughly
at chance. The spelling model also found the correct candidate
and cut in about 91% of high-confidence cases in the abbreviated
form. It reached about 88% in the expanded form, below the
preset 90% requirement. The next check will use the same kind
of deliberate edit on held Voynich training transcriptions to
see how the detector behaves on that spelling system.

## Frozen evidence

All 123 held page events qualify in both forms. There are 4,566
matched abbreviated and 3,897 matched expanded assignments.
The count of eligible positive cases matches the E1897
one-unseen panel in every fold before pairing.

| Model | Abbreviated assignment accuracy | Expanded assignment accuracy | Abbreviated correct / accepted | Expanded correct / accepted |
|---|---:|---:|---:|---:|
| FUSE | .50371 | .50725 | 0 / 83 | 0 / 104 |
| SPELL | .91163 | .89784 | 3,433 / 3,782 | 2,727 / 3,083 |
| MIX | .91012 | .89648 | 3,349 / 3,707 | 2,664 / 3,028 |

| Assignment score gain | Abbreviated | Expanded |
|---|---:|---:|
| SPELL minus blind | +.47044 [.40886,.52927] | +.41736 [.35127,.48133] |
| SPELL minus FUSE | +.49451 [.43956,.55166] | +.43823 [.37627,.49705] |
| MIX minus blind | +.46473 [.40325,.51957] | +.41187 [.34413,.47115] |
| MIX minus FUSE | +.48880 [.43228,.54446] | +.43274 [.37079,.49271] |
| MIX minus SPELL | -.00571 [-.01162,-.00007] | -.00549 [-.01208,.00034] |

Scores are bits per assignment with equal page-event weight.
SPELL and MIX pass both detector gain margins in both forms
and after all deletions. Neither passes the joint exact recovery
criterion. SPELL's mean log score on the joint event of choosing
the correct candidate and cut is -.99671 and -1.15800 bits.
The FUSE branch gives the true cut zero probability as designed.
Its nonzero confidence counts therefore all represent errors.
An accepted error can also be a confident intact candidate.

The frozen outcome is **UNSEEN_PIECE_SPACE_DETECTS_ONLY**.
This is a matched one-of-two detection task on one deliberately
edited historical edition in two scholarly forms. Real
transcription disagreements need not contain one missing space
or two intact pieces. The result does not identify one in
the Voynich manuscript.

## Audit and closure

Independent AUDIT_PASS, maximum numerical difference 8.88e-16.
Producer 42.9 seconds and auditor 45.5, both below 379 MiB.
Verified both source journals, output hashes and E1897 positives.
Four exact historical passes closed. No manuscript or protected
data entered. The first invented self-import error is preserved.
[Protocol](../experiments/E1898_UNSEEN_PIECE_SPACE_PROTOCOL.md)
and closure.
