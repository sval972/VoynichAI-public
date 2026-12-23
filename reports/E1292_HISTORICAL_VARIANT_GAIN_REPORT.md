_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1292 — Earlier-page variants also help in known writing

## Plain language

Similar words on earlier lines improved the Voynich model even
after it accounted for exact repeats. We applied the same rule
marks and the other expands them. The model scored the same
aligned target words in both readings and used only donor words
on older lines of the page.

Adding variants improved prediction in both readings. The
marked reading cleared the preset threshold. The expanded
reading's gain fell just short, so the combined decision is
unresolved. This shows that a positive gain can occur in a
known text. It does not establish whether the larger Voynich
estimates survive comparison at similar word lengths, donor
counts and baseline expectations.

## Frozen results

Freeze `773b249cce`. The support gate passed. The archive
reconciled 59,158 accepted pairs, 4,068 exclusions and 11,347
runs across 123 pages. There were 13,716 eligible targets,
of which 1,958 were selected by the frozen page cap and
record-ID hash rule. Counts of target opportunities removed
were 15,514 too short, 16,851 with unrepresented codepoints
or boundary, and 1,730 without an older same-length donor.
There were 42,743 distinct probability queries.

| Contrast, bits per target | FAC, marks retained | DIPL, marks expanded |
| --- | ---: | ---: |
| BOTH minus EXACT, primary | +.02849 [+.02092, +.03619] | +.00894 [+.00246, +.01587] |
| BOTH minus VARIANT | +.04400 [+.03651, +.05263] | +.04780 [+.03996, +.05628] |
| BOTH minus BASE | +.07592 [+.06496, +.08769] | +.05955 [+.04882, +.07041] |
| EXACT minus VARIANT | +.01551 [+.00412, +.02697] | +.03886 [+.02819, +.04941] |
| EXACT minus BASE | +.04743 [+.03944, +.05626] | +.05061 [+.04232, +.06042] |
| VARIANT minus BASE | +.03192 [+.02409, +.04015] | +.01174 [+.00479, +.01909] |

Equal-page means and paired 95% ranges. There were 458/470
targets with exact matches and 900/871 with variant matches in
FAC/DIPL. The primary pooled estimates were +.02885 and +.00922.
Both primary ranges are positive. DIPL's mean misses the .01-bit
criterion and neither a joint directional nor a joint equivalence
decision follows. The registered result is `UNRESOLVED`.

Six owned checks and both metadata preflights passed. Producer
42.77 s, independent probability audit 45.40 s. Four historical
archive passes closed. The control uses one historical source,
original codepoints, a fold-specific alphabet and bounded target
and donor selection. The two readings share a source and cannot
provide independent replication. The next comparison should
use shared support before judging differences from E1291. No
language inference or certified breakthrough follows.

See [the protocol](../experiments/E1292_HISTORICAL_VARIANT_GAIN_PROTOCOL.md)
and the closure.
