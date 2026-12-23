# E1465 — Separate ch and sh forecasts leave continuation unresolved

4 November 2026, cycle 78 block 5. `UNRESOLVED`, independent
`AUDIT_PASS`. Frozen in `b0d5507ce8`.

## Plain-language account

We asked whether the sign immediately after `ch` or `sh`
is easier to predict if the model knows which pattern it
follows. Both forecasts knew the sign before the pair, the
pair's position within the word, how much word remained and
the word's role on the line. The fitting calculation gave
`ch` and `sh` equal weight in every matched context, so a
more frequent form could not dominate the shared forecast.

Keeping separate rules gave lower average scores in both
transcriptions. Both uncertainty intervals include zero,
and the differences also miss the preset small-gap rule.
On unfamiliar whole spellings the separate rules again
scored worse on average, with a clearer loss in ZL than
in IT. These results leave the shared-state proposal
unresolved. They concern the next typed sign, with the
position and length cues already supplied.

## Frozen results

Distinct minus shared, equal physical-group bits per
supported next-sign target with paired 95% ranges.

| Witness | Supported / candidates | Supported groups | Primary score difference | Unfamiliar targets | Unfamiliar score difference |
| --- | ---: | ---: | ---: | ---: | ---: |
| ZL | 1,660 / 2,412 | 43 | −.079896 [−.224279, +.010074] | 411 | −.181909 [−.370512, −.039525] |
| IT | 4,487 / 5,757 | 45 | −.006616 [−.074771, +.034220] | 856 | −.115173 [−.304498, +.010997] |

Both primary and both descriptive unfamiliar-support gates
pass. The supported `ch`/`sh` counts are 1,052/608 ZL and
2,845/1,642 IT. The 6/12 terminal occurrences lack a
following sign and stay recorded separately. The pooled
primary differences are −.020884 ZL and +.000593 IT.
All lines, including those with no occurrence, were retained.
Neither witness's result can substitute for the joint rule.

The audit used a separate literal traversal, subtractive
other-fold counts and exact fractional balancing. Owned
checks confirmed word boundaries, normalization and the
matched class-averaged law. The audit reproduced every
target, coverage count and score within tolerance. Four
derived TRAIN passes closed. Producer 0.47 seconds,
auditor 0.79 seconds. The related transcriptions and reused
TRAIN groups provide no physical identity, sound, meaning
or intermediate breakthrough.

## Next decision

Screen one directional emission test before the cycle review.
Predict which pattern occurs at an interior position using the
preceding sign versus the following sign, on the same positions
and with the same position and line-role controls. A rule that
chooses a variant from its preceding context predicts a left
advantage. A following-context rule predicts the opposite.
A position-only forecast provides the shared benchmark. This
changes the target from the following sign to the `ch`/`sh`
choice and can use only the saved derived target records.
Keep any physical or phonetic inference open.

[Protocol](../experiments/E1465_CH_SH_CONTINUATION_PROTOCOL.md) · Closure
