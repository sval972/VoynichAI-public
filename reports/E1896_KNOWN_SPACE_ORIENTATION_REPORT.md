# E1896 - Usual fragment orientation favors intact words in a known-space control

## In plain language

Months of work found that unfamiliar Voynich words are easier
to predict with fragments in their usual orientation. We checked
whether this advantage identifies a removed space. In a historical
edition, we deliberately joined two originally separate words and
matched each joined string with an intact word of the same width
on the same page. Both looked plausibly splittable.

The usual-orientation cue tended to favor the intact words.
It chose the deliberately joined candidate less often than a
blind guess. The established detector still worked well, but
adding the orientation cue made it worse. This makes the earlier
Voynich orientation result evidence about spelling structure.
This control supplies evidence against interpreting the usual
orientation advantage as the direct signature of this tested
kind of space removal.

The historical test supplied familiar source words. The next
known-answer question is whether the true cut can be recovered
when one or both words were unseen in fitting.

## Frozen evidence

Both views retain all 123 page events and exactly match E1877's
per-fold assignment hashes. The comparison uses 2,928 abbreviated
and 2,801 expanded assignments and a common width and page within
each pair. Fits exclude all scored pages.

| Measure | Abbreviated | Expanded |
|---|---:|---:|
| DIR accuracy | .28889 | .35463 |
| Established FUSE accuracy | .95478 | .94739 |
| FUSE with DIR accuracy | .88716 | .87322 |
| DIR minus blind score | -3.50825 [-3.76971,-3.25467] | -4.56561 [-4.89977,-4.23555] |
| FUSE with DIR minus FUSE score | -.78037 [-.93655,-.63649] | -.78671 [-.92856,-.65097] |
| NORMAL minus SWAP assignment score | -1.53847 [-1.74515,-1.33487] | -1.33016 [-1.50200,-1.17137] |

Scores are bits per assignment, with pages given equal weight.
Every displayed score decrease survives all page deletions.
The established detector reproduces the E1860 accuracies and
passes its benchmark. Direction alone and the additive use miss
their frozen rules. The outcome is **KNOWN_SPACE_ORIENTATION_OPEN**
under the prospective decision labels.

The raw usual-minus-swapped spelling advantage is +2.393 and
+2.467 bits on intact words. It is -.174 and -.831 on the
deliberately joined pieces. The paired differences are -2.567
[-2.903,-2.244] and -3.297 [-3.745,-2.865]. These were descriptive
measures. An inverted cue was never a fitted or preregistered
detector. The comparison ranks matched candidates and does
not evaluate the cut's exact position. Both editorial forms are
of the same historical text. The result is scoped to this
known intervention and supplies no reading of a Voynich word.

## Audit and closure

Independent AUDIT_PASS with maximum difference 1.78e-15.
Producer 31.3 seconds and auditor 26.7, both below 323 MiB.
Verified both source journals, output hashes, all E1877 fold
matches and the E1860 FUSE accuracies. Four historical passes
closed. No manuscript or protected pass. The first small
invented fixture lacked proper fragments at the needed width.
The failed check was preserved and the corrected fixture passed.
[Protocol](../experiments/E1896_KNOWN_SPACE_ORIENTATION_PROTOCOL.md)
and closure.
