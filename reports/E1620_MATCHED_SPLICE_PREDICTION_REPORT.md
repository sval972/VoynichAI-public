_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1620 — Same-page splicing helps, but one-edit copying predicts unfamiliar words better on average

## In plain language

We asked each model to guess the inside of a word after giving it the
word's length and outer signs. One model learned spelling patterns from
other training groups. Its rivals spent the same extra probability on
changing one sign of a word from another line on the page, combining
two word parts from the page, or combining parts from an equally sized
pool from other training groups.

The same-page splicer improved on the spelling baseline in both
readings, even for words missing from both the page donor pool and the
training vocabulary. The same-page donor pool also beat the matched
external pool overall in both readings. For unfamiliar words, however,
one-edit copying improved more on average. The ranges for the direct
comparison of splicing with editing still included zero. The study
therefore gives no joint winner. It shows that recorded page vocabulary
helps the specified forecasts, with competing mechanisms still open.

The models could use every other recorded line on a page, including
lines that may have been written later. Word lengths and edges were
given, and only queries with matched donor opportunities were scored.
This supplies no historical donor assignments or meanings. Park the
fixed splice proposal and compare a different kind of evidence next.

## Frozen predictive evidence

`UNRESOLVED_MATCHED_SPLICE_PREDICTION`, `AUDIT_PASS`, freeze
`15f88b78cb546dba9c336036fde1d19cfbc39e28`. Equal-group gains in
bits per correct whole interior. Brackets are descriptive 95% ranges.

| View and cohort | PAGE SPLICE − BASE | PAGE SPLICE − PAGE EDIT | PAGE SPLICE − MATCHED SPLICE |
| --- | ---: | ---: | ---: |
| ZL all | +.357548 [.200773,.531117] | +.241667 [−.028299,.467193] | +.316955 [.169769,.489430] |
| IT all | +.270252 [.154984,.407481] | +.211840 [.041581,.375560] | +.279886 [.170721,.406796] |
| ZL novel | +.237821 [.051848,.436897] | −.419222 [−.994415,.023130] | +.109922 [−.091015,.309312] |
| IT novel | +.419958 [.194384,.646889] | −.446487 [−1.102225,.060772] | +.267879 [.047838,.504182] |

EDIT minus BASE for novel forms is +.657043 [.269183,1.167498]
and +.866445 [.416949,1.456904]. Its all-word ranges include zero.
The final decision requires PAGE SPLICE to beat all three rivals
by the frozen criteria. The individual results cannot replace it.

ZL scores 1,982 words in 31 groups, 295 novel in 24. IT scores 5,810
in 41 groups, 889 novel in 35. PAGE SPLICE hits 1,465/4,394 overall
and 49/203 novel. EDIT hits 1,092/3,590 overall and 68/204 novel.
The matched splice control hits 1,180/3,759 overall and 45/149 novel.
An active hit means strictly positive proposal probability and does
not compare the amount of mass. The result addresses predictive
probability at matched literal shape, on adaptive TRAIN and related
readings. No complete production mechanism, language, meaning or
certified intermediate breakthrough.

Maximum audit difference 4.441e-16, with all exact probabilities,
donor hashes and dispositions agreeing. Producer 17.60 s, auditor
21.20 s, both below 173 MB. The first invented fixture used invalid
grouped-code strings and failed the input guard. The original gzip
and failure are preserved. The corrected owned fixture passed before
native data access. Two TRAIN passes consumed and closed. No raw,
