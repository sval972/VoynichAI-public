# E1928 - Recombined forms beat complete identities and lose to spelling

## In plain language

We asked whether a list of familiar complete forms
helps a model predict new unspaced Voynich lines.
One model uses familiar forms. The other recombines
their halves while preserving the learned halves,
their widths and the two signs at the join. The
recombined model predicted the signs slightly better
in both transcriptions. Both options made worse
predictions than the spelling model they started from.
We will now test whether that stronger spelling law,
trained on recorded cuts, can reproduce the observed
repetition compared with the same law trained on
relocated cuts.

## Evidence

All off-fold fits cleared the matched recombination
gate. Each ZL fit has 156–211 cells that can generate a
previously unseen combination, with 2,329–3,424 eligible
training occurrences. IT has 316–404 such cells and
6,585–9,110 occurrences. Matched expected sign and
bigram counts are exact. The fitted distinction is
the pairing of the learned halves. Longer sign
sequences spanning their join can also differ.
Both laws use the same actual type-count smoothing mass
and the same role-specific width and spelling model.
True query counts and cuts are absent.

| Difference | ZL bits/sign [interval] | IT bits/sign [interval] |
|---|---:|---:|
| HALVES − WHOLE | +.01468 [.01009,.01980] | +.01411 [.01009,.01816] |
| HALVES − SPELL | −.05107 [−.06385,−.03986] | −.03577 [−.04206,−.02960] |
| WHOLE − SPELL | −.06575 [−.08128,−.05159] | −.04988 [−.05762,−.04244] |

Equal-group intervals use 2,000 draws. Both deletions
and point margins support HALVES over WHOLE. Both
lexical laws also lose to the continuous sign model.
The registered result is COMPLETE_WORD_RECOMBINATION_HALVES_ONLY.
These effects concern forecasts of the entire sign
stream, in contrast to E1901's placement conditional
on already visible signs.

## Verification and next step

The initial owned completion check expected the wrong
support field after both invented scoring phases passed.
Preserve the full original outputs and failure. Both
corrected invented phases pass. Native archive hashes,
all 2,257 loci, exact matched fit margins and E1924
SPELL and STATIC_TWO line scores agree. The independent
audit is within 1.82e−12. Phases 75.24 and 113.44
seconds below 121 MiB. Freeze
541507294eaf7cad5ec2405475d80e3a4f557f2e.
Both exact E008 TRAIN passes closed. No protected
data, raw sources, images, external retrieval or rerun.

The specified literal-identity addition does not solve
the recurrence question. A lower score for these
trained lexical components leaves other generators
open. Park generation from their inferior forecasts.
Calibrate the E1924 recorded versus relocated standard
spelling law directly. Generate actual signs and latent
segments with the same widths and without target
divisions. Compare recurrence on its latent segments
and after E1912's fixed inference. This conditional
mechanism result is below the intermediate-breakthrough
standard and establishes no language or meaning.
