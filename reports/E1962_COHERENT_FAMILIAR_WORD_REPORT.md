# E1962 - One complete-word law for held Voynich lines

## In plain language

Earlier tests gave each model half of a Voynich word and asked it to
predict the other half. This time we asked it to predict the entire
spelling, while still giving it the length, line role and whether
the word had appeared in the fitting material. We compared same-page
clues from other lines with equally weighted clues from other
manuscript groups. The same-page clues improved whole-word prediction
in both transcriptions. When one half was supplied, the advantage was
less reliable and sometimes reversed. The same model still predicted
too few repeats. A useful next check is whether any weighting of
these donor words can account for repeats whose spellings were absent
from the donor lines.

## Frozen evidence

**COHERENT_FAMILIAR_WORD_OPEN**. Full-word score gains in both
witnesses meet their individual criteria. The corresponding
conditional scores and exact repeat rates miss the conjunction.

| Witness | Local over other groups | Local over join baseline | Local over factorized plus local memory |
| --- | ---: | ---: | ---: |
| ZL EVA | +.12215 [.05905,.18772] | +.14294 [.07655,.21279] | +.18540 [.11644,.25961] |
| IT EVA | +.06318 [.01221,.11697] | +.11813 [.06766,.17113] | +.29777 [.24084,.35622] |

Values are equal-physical-group bits per familiar target, with fixed
95% group ranges. All six full-word effects clear .02 in point and
every group deletion, with positive lower endpoints. Informative
positions number 3,228 in 30 groups and 10,464 in 42 groups. The
scored cohorts have 3,732 and 11,104 familiar positions.

Projected local over other-group means by visible half are +.02547
and +.01728 for ZL, and −.03114 and −.06700 for IT. No panel meets the
preregistered positive rule. The IT tail result favors other-group
memory under that matched full-word mixture. The independently
weighted two-direction diagnostic gives +.04726, +.03095, +.03876
and +.02865 bits, all above the frozen positive threshold. At the
population being scored, the fixed-half marginal terms therefore
carry much of the complete gain. Exact chain-rule checks account
for the difference. The single joint updates and separately
weighted conditions generally give different effective strength
to the same collection of donor words.

The coherent local law has repeat shortfalls of **10.059**
[3.783, 18.931] in ZL and **5.972** [3.534, 8.362] in IT per
thousand different-line familiar target pairs. Both remain above
the 1-per-thousand threshold after every deletion. The raw counts
are 1,393 matches in 99,015 opportunities and 7,690 in 730,204.
Familiar-only denominators and absence of a supplied true half
change the comparison with E1955; the rate values should not
be numerically interpreted as a decrease or increase over it.

## Scope and audit

Freeze 6902213d53. The 183 page records and 252 retained parity
parts match each E1955 orientation in scope, source stock hashes
and familiar repeat counts. Both new archives are byte-identical.
The producer and auditor took 139.3 and 142.2 seconds, with
about 99 MiB peak. Two E008 strict TRAIN passes close. No grammar file, historical
source, protected data, raw source, image or outside access.

The common joint law removes the supplied true half from the
complete forecast. It still knows width, role, familiar status
and the complete spelling identity of its other-line donors.
A local advantage under these conditions is evidence of available
page-related spelling information. It does not establish the cause
of that information or a historical reading.

[Protocol](../experiments/E1962_COHERENT_FAMILIAR_WORD_PROTOCOL.md) |
Closure
