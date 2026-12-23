_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1595 · What helps recover a recorded cut among two-word parses?

## In plain language

The earlier test found joined strings that can be divided into two words in
several ways. We used 30 actual windows where both recordings agree on the
cut and none of the competing word pairs occurs in the fitting groups.
Every forecast received the same word inventory, possible cuts and position
information. One used word lengths. A second added how common the individual
spellings were. A third also used the tendency for a y ending to face a q
opening at a word boundary.

The two spelling forecasts each put the recorded cut first in 24 of 30 cases.
The length forecast did so in 21 and tied in two. Spelling frequencies improved
the probability assigned to the recorded cut over lengths alone. The extra
boundary cue made a small difference whose uncertainty range includes zero.
Neither spelling forecast beats the other by the required margin, so the
overall comparison remains unresolved.

This tests a useful part of boundary recovery under a supplied vocabulary and
word count. The two recordings could share an error, and a model may fail if
the right words are absent from its inventory. A next comparison can remove
the supplied word count and measure what changes. No word has been read or
translated.

## Frozen evidence

`UNRESOLVED_PAIRED_CUT_RECOVERY`, `AUDIT_PASS`, freeze
`70624e39b257fb1ab4fe30ff71b0958a4748a3db`. Reproduced all 3,063 word
positions, 2,622 adjacent windows, 338 supplied word types and 600 challenge
stream keys. Fifty-two windows match the keys with the recorded cut in the
candidate set. The 22 with a candidate pair seen off-fold remain separately
identified. No matching stream has a recorded cut outside the supplied set
in this cohort. The 30 primary novel-pair windows span 18 physical groups.

| Gain in bits per query | Equal-group mean | 95% fixed group range |
| --- | ---: | ---: |
| SPELL minus LENGTH | +.373085 | [.011595, .716267] |
| EDGE minus LENGTH | +.388922 | [.045439, .717873] |
| EDGE minus SPELL | +.015837 | [−.003917, .041931] |

The winner rule requires a gain greater than .05 and positive lower endpoint
over both rivals. No winner. The two contrasts with LENGTH meet their individual
score criteria. All models have the same supplied length-triple marginal and
candidate sets. Both spelling forecasts use the fixed 338-type inventory, which
includes words attested in eventual query groups. Fitted counts exclude those
groups. This is a paired-reading, conditional inverse component. It does not
test unknown-vocabulary refusal, physical truth, grammar, language or translation.

## Reproduction and closure

The complete audit candidate agrees on all rational probabilities, ranks,
identities, folds and draw indices. Maximum numerical difference 2.221e-16.
Producer 1.365 s and auditor 2.083 s, both under 99 MB. All four exact
derived TRAIN passes closed. No protected role, raw transcription, image,
