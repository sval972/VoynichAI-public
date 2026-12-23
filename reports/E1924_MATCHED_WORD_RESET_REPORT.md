# E1924 - Recorded cuts improve forecasts under a matched spelling reset

## In plain language

We hid all the spaces on new lines. One spelling
model learned its rules from the recorded spaces on
other pages. A second learned from the same letters
with some internal spaces moved, keeping every line's
word-width inventory. Both had to predict the whole
new unspaced line, using only its length. The model
trained on recorded spaces did better by about a
tenth of a bit per sign in both transcriptions.
It showed no reliable advantage over the stronger
continuous sign model. The next test asks whether
the useful boundary information can improve that
continuous model while keeping the preceding signs
available across a possible cut.

## Frozen evidence

The shifted training version preserves continuous
signs, the first and last words and the entire width
inventory of each line. There are 528 of 682 ZL lines
in 41 groups and 1,303 of 1,575 IT lines in 43 groups
with at least two moved cuts. The total displaced
cut locations are 2,625 and 7,001. All original lines
and groups remain in the fit or query stages under
their existing folds.

Both spelling models sum over the same possible
partitions of at least three words. They divide by
the same width-only probability of the entire line
length. The two sign inventories are identical.
Omitted signs use the inherited unknown probability
distributed uniformly over the common fixed alphabet's
missing signs. The held line provides no actual
count, cut or isolated word to any forecast.

| Forecast contrast | ZL bits/sign [interval] | IT bits/sign [interval] |
|---|---:|---:|
| RECORDED − DECOY | +.10229 [.07832,.12547] | +.11134 [.08249,.13388] |
| RECORDED − STATIC_TWO | −.01040 [−.03869,.01975] | +.01095 [−.01520,.03242] |
| DECOY − STATIC_TWO | −.11268 [−.13893,−.07989] | −.10038 [−.11930,−.08067] |

The minimum group deletions for RECORDED versus
DECOY are +.09894 and +.10899, above the .01 rule.
Group intervals use 2,000 paired draws. Comparison
with STATIC_TWO misses the rule for both witnesses.
The registered outcome is MATCHED_WORD_RESET_BOUNDARIES_ONLY.
The two reset fits differ in where observed internal
training cuts are placed. Exact widths, likelihood
graph and model capacity are matched.

## Verification and next decision

The independent reverse graph and rational spelling
audit match forward scores within 1.82e−12.
STATIC_TWO probabilities and all page identities
match E1922. Native phases ran 66.77 and 120.76
seconds, under 147 MiB. The initial source-free
binding attempted the wrong historical E1180 closure
filename. It was corrected to the archived native
closure before registration and actual data access.
The freeze is 06ec424ca7d3a4244188d7eca09904e75404ef1b.
Both exact E008 TRAIN passes closed with no retry,
raw or protected text, image or external access.

The observed gain is evidence that the precise
internal training cuts carry predictive information
under this spelling model. The result does not
establish that the cuts reflect physical or
linguistic word boundaries, or reach a certified
intermediate breakthrough. Keep the same width and
decoy comparison. Instead of discarding sign
history at a proposed cut, add length and position
roles to the strong continuous two-sign prediction
and test whether placement still contributes.
