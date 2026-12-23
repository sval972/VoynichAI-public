# The published shelf fails on many words after a legal start

4 November 2026. Cycle 76 block 3. E1452 frozen at `7317af6165`.
POST_START_GAP, DOWNSTREAM_DOMINANT, EMISSION_DOMINANT.
AUDIT_PASS.

## Plain-language account

The preceding test showed that the published shelf sometimes
cannot draw the observed first sign of a word. We traced each
complete word from the compartment determined by the actual
preceding word. The test checked every observed sign and
whether the shelf could continue or stop there. Each word
started independently from its observed context, so a failure
in one word did not force later words to fail.

Even when the first sign was available, about half the words
failed when each physical group counted equally. Most of the
first failures after a legal start involved a later sign missing
from its compartment. Impossible stops and continuations were
less frequent. Adding first signs alone would therefore leave
many contradictions to the published stock.

## Observations

These counts describe the first failure, with categories
mutually exclusive. A stop or continuation can fail at the first
position even though the sign itself is available there.

| Witness | Missing start address | First sign forbidden | Later sign forbidden | Stop forbidden | Continue forbidden | Complete positive path |
|---|---:|---:|---:|---:|---:|---:|
| ZL | 44 | 602 | 2,191 | 169 | 131 | 1,780 |
| IT | 108 | 1,570 | 5,102 | 480 | 325 | 4,181 |

There were 4,271 ZL and 10,088 IT words with allowed first
signs. Their pooled failure rates were .58324 and .58555.
The registered rates and differences below weight physical
groups equally. Intervals are paired 95% resampling ranges.

| Measure | ZL | IT |
|---|---:|---:|
| Complete path among represented starts | .44885 [.40147, .49588] | .44688 [.40394, .48829] |
| Failure among first-sign-allowed words | .50068 [.45189, .54917] | .49972 [.45698, .54331] |
| Post-start minus first-sign failure, among represented starts | .33583 [.29440, .37678] | .32898 [.29349, .36392] |
| Stop and continue minus later-sign failure, among allowed first signs | −.31368 [−.37097, −.25272] | −.30892 [−.35984, −.26202] |

All support gates passed. The auditor used the observed prefix
to derive each state independently of the producer's graph
walk. It reproduced 16,683 parsed opportunities, the E1451
first-emission partition, every first-zero identity and all
positive path probabilities. Six derived passes closed.
Known fit groups f2 and f7 were excluded. The transcriptions
represent the same manuscript.

## Inference and next decision

The frozen inventory fails broadly within words, with missing
emissions accounting for most observed first failures after
a legal start. These counts concern the first contradiction,
so they do not measure what would happen after all missing
emissions were repaired. The boundary and stop observations
are conditional on the fixed grouped transcription. They
constrain this particular stock and fall short of an
intermediate breakthrough.

Close the complete-word trace. Screen a necessary repair bound
using only its saved first-zero records. Group the demands by
compartment, sign, age and required action. Count how many
tablets would have to be added even to cover these first
contradictions while keeping the original stock. This differs
from E1191's from-scratch minimum on all observed events.
Check feasibility under the published stock's threshold
ceiling separately. No fitted replacement stock is needed.
