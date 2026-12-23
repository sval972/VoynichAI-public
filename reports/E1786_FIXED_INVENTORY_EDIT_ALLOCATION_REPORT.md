# E1786 — Page inventories account for the direction of the cross-line excess

## In plain language

Earlier tests found more near matches across lines than a
copy model with fixed word probabilities could generate.
Here we gave the model the whole vocabulary actually used
in each page, line role and spelling class. We asked what
would happen if those same words were assigned at random
to the same line slots.

The observed rate is lower than this new expectation in
both representations. That points toward relatives being
concentrated within lines once the page vocabulary is
held fixed. The conservative probability bound is too
wide for the frozen rule, so line allocation remains
unresolved. Next fix each line's vocabulary and test
whether near neighbors specifically favor adjacent slots.

## Evidence and limits

The all-cell counts reproduce the 68,600 eligible pairs,
1,696 exact repeats, 4,813 EVA one-edit and 5,379 STA1
one-edit matches. The primary cohort selects cells with
positive conditional edit variance.

| Units | Active groups | Cross-line / within-line opportunities | Observed edit rate | Fixed-inventory expected | Residual | Conservative conditional bound |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| EVA | 36 | 65,474 / 3,873 | .087064 | .100056 | −.012992 | .51044 |
| STA1 | 37 | 65,510 / 3,882 | .112226 | .122775 | −.010548 | .80153 |

The point rates and exact variances coincide in the
two related readings. EVA group resample ranges are
[−.02747,−.00106] and [−.02806,−.00137]. STA1 ranges
cross zero. Every deletion has the same negative sign.
The full conditional bounds miss .01. The exact-repeat
diagnostic residuals are near zero and unresolved.

The inventory test conditions on much more information
than the off-fold copy bound. Its point direction does
not establish that a page-only process fits, that local
editing generated the text, or how words were ordered.
The test concerns the recorded line allocation of known
aligned forms, not a language or meaning.

AUDIT_PASS, maximum resampling arithmetic delta 3.47e−18.
Both E008 derived TRAIN passes closed. Producer 11.97 s
and auditor 14.64 s, under 100 MB. No protected, raw,
prior outcome or outside access.
[Protocol](../experiments/E1786_FIXED_INVENTORY_EDIT_ALLOCATION_PROTOCOL.md)
and closure.
