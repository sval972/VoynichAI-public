# E2086 — Three signs improve whole-word scores at exactly shared widths

## In plain language

We asked whether looking two signs back helps a model
predict an entire Voynich word when the alternatives put
exactly the same probabilities on word lengths. We hid
whole physical groups from fitting and compared models
on their original noninitial words. The two-sign history
improves complete forecasts in both transcriptions. It
also improves scores on words absent from the fitting
sample. The stronger fitted word-stock model assigns a
better overall fraction of its probability to unfamiliar
words, but assigns less to the unfamiliar spellings that
actually occur.

All three models treat words independently within each
role and predict too few exact same-role repeats. This
leaves an essential sequence feature unexplained. The next
bounded question is whether the spelling advantage holds
under a frozen fit on the already-used validation roster
covered by the existing narrow standing authority.

## Frozen comparative evidence

**MATCHED_WIDTH_TRIGRAM_ADVANTAGE**. Same normalized
length marginal per fit and role, with no held word length
supplied to any model. Effects are equal physical-group
bits per word with 2,000 paired group resamples and
all group deletions. The realized unfamiliar subset is
diagnostic. All its scores still forecast the whole word.

| Witness and cohort | Words/groups | Trigram − bigram [range] | Trigram − CAL_CLOCK [range] |
| --- | ---: | ---: | ---: |
| ZL all | 5,000/43 | +0.81854 [+0.71228, +0.90873] POSITIVE | +0.50773 [+0.39169, +0.60956] POSITIVE |
| IT all | 12,676/45 | +0.89086 [+0.81392, +0.96069] POSITIVE | +0.40163 [+0.30479, +0.49266] POSITIVE |
| ZL unfamiliar | 1,300/43 | +0.19874 [+0.01499, +0.38349] POSITIVE | +1.06499 [+0.88629, +1.24972] POSITIVE |
| IT unfamiliar | 2,557/45 | +0.43341 [+0.25172, +0.60386] POSITIVE | +1.45861 [+1.29283, +1.63762] POSITIVE |

CAL_CLOCK gains +.31081/+.48923 bits over bigram on
all words. Its unfamiliar scores lose −.86626/−1.02520
bits to bigram, both negative. The observed equal-group
unfamiliar rates are 29.525% in ZL and 22.955% in IT.
The observed exact same-role repeat rates are 1.792% and
1.404% on 4,741 and 12,388 eligible positions.

| Witness and readout | Bigram | Trigram | CAL_CLOCK |
| --- | ---: | ---: | ---: |
| ZL unfamiliar | −16.71560 [−20.08188, −13.44384] NEGATIVE | −2.90722 [−6.06909, +0.52097] OPEN | +0.05364 [−3.34788, +3.53888] EQUIVALENT |
| IT unfamiliar | −14.55890 [−16.75330, −12.33145] NEGATIVE | −2.45574 [−4.83141, −0.05935] EQUIVALENT | +1.18558 [−0.96134, +3.43167] EQUIVALENT |
| ZL exact repeat | +1.52042 [+0.94204, +2.13496] POSITIVE | +1.42300 [+0.84253, +2.03775] POSITIVE | +1.47443 [+0.94402, +2.09224] POSITIVE |
| IT exact repeat | +1.11188 [+0.78143, +1.45923] POSITIVE | +1.02100 [+0.69219, +1.36052] POSITIVE | +1.02446 [+0.68753, +1.36411] POSITIVE |

Calibration entries are percentage-point gaps
observed minus predicted. All models underpredict
repeats under the .5-point equivalence requirement.
CAL_CLOCK passes unfamiliar-mass equivalence
in both views. Trigram passes it in IT and is open
in ZL under the five-point rule. The absolute and
relative results use the same complete models.
Conditioning on observed unfamiliar status to tabulate
whole-word scores supplies no novelty information to
those forecasts. Separate witness estimates share
manuscript pages. This is structural evidence at a
specified spelling and role representation, with no
independent confirmation, decipherment or certified
intermediate breakthrough.

## Verification and closure

Freeze `33d2e6bc5b1229af9ae56ed5e34d63f72b622311`.
Producer SHA256 `ba62df6624d389825b3fbb6bfa9d6a4575778d26f90131a0d6c83418f5045ac0`.
Independent forward and backward stopping recurrences,
direct trigram table reconstruction, held-fold and numeric
output reconstruction pass. Both phases use one exact
E008 derived TRAIN pass and now close. Producer 11.728 s
and auditor 12.438 s, under 137 MiB. Maximum numerical
delta 2.132e−14 and 4,831,672 decoded result bytes.
No old result body, raw, image, protected or outside access.

[Protocol](../experiments/E2086_MATCHED_WIDTH_TRIGRAM_PROTOCOL.md) |
Closure
