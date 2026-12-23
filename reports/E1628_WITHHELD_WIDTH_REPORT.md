_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1628 — Whole-piece learning helps even with piece boundaries withheld

## In plain language

Earlier models were told where the pieces of each word lay. This
time they received only the word length and line role. All three
learned the same distribution of possible piece sizes from other
training groups. For any candidate word they added its probability
over every supported way of dividing it. They gave the same odds
to each individual letter at each position.

The model that learned whole pieces still predicted better than
both rivals, including for words it had never seen in training.
The gain was smaller than when the true pieces were supplied,
but it passed the registered prediction rule in both readings.
The invented words still had too few runs that reach two `i`
signs, and too few exact or one-sign-different neighbors.

Learning co-occurrence inside candidate pieces helps this spelling
model even when boundaries are unknown. It leaves the historical
writing process and every word's meaning open. A separate historical
control can now ask whether a known writing convention changes
the same run statistic without changing the underlying text.

## Frozen results

`JOINT_GAIN_WITH_WIDTHS_WITHHELD`, `AUDIT_PASS`, freeze
`9c2d6aeff33bcec69350ca727bd95e470641637b`. The predictive flag
passes. Duration and adjacency fail. Equal-group log gains are
bits per whole word.

| View and cohort | JOINT − LATENT | JOINT − INDEPENDENT |
| --- | ---: | ---: |
| ZL all | +.284844 [.249716,.328076] | +.320054 [.283367,.363234] |
| IT all | +.271165 [.238923,.304148] | +.294101 [.261719,.327327] |
| ZL novel | +.490999 [.402350,.587187] | +.555953 [.458334,.663302] |
| IT novel | +.465853 [.382224,.557509] | +.504885 [.416555,.599041] |

All eight comparisons pass on 5,000/12,676 words in 43/45 groups,
including 1,300/2,557 novel forms. A positive multi-sign plan was
available for 4,889/12,352 words overall and 1,286/2,547 novel.
The actual plan is present for 4,853/12,453 overall and
1,165/2,351 novel. No score is filtered by actual plan presence.

| Diagnostic | Native ZL | JOINT ZL median | Native IT | JOINT IT median |
| --- | ---: | ---: | ---: | ---: |
| i S2 | .713729 | .565532 | .720935 | .553323 |
| i S3 | .029343 | .013431 | .034208 | .019271 |
| i D | .480067 | .302733 | .485540 | .289871 |
| Adjacent exact repeats per 1,000 | 11.987 | .775 | 11.241 | 1.606 |
| Adjacent substitutions per 1,000 | 20.688 | 7.759 | 21.228 | 9.469 |

LATENT gives i D .278747/.254502 and INDEPENDENT .254446/.245275.
All three fail the i D and both adjacency comparisons. Models
share the ordered-width prior and output marginals and are given
literal lengths and layout. Some generated words cannot be
canonically split at the sampled widths. The scored literal
probabilities sum across the complete declared width menu. No
physical alphabet, accepted mechanism, meaning or certified
intermediate breakthrough.

All 234 cohort hashes and the exact width-plan counts agree.
Maximum numerical audit difference 2.221e-16. Producer 49.12 s,
auditor 47.31 s, both below 170 MB. Two exact TRAIN passes
closed. No raw, protected, images, outside source, earlier
