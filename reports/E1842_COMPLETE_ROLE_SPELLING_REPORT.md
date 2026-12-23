# E1842 — Neither role spelling law explains unfamiliar endings

## In plain language

We compared three ways of spelling a whole word. One
used the same spelling rules at every place in the
line. One allowed line position to change the last two
signs. One also allowed line position to change the
earlier signs. Each knew the length and line position
of the word, and learned from other groups of pages.

Allowing a different beginning did not reliably improve
predictions for unfamiliar line endings. In IT, both
role-sensitive laws improved predictions for line
endings considered together, but the improvements did
not extend reliably to unfamiliar endings. All three
generated too few unfamiliar endings and too few
adjacent one-edit pairs. The next test checks what the
two earlier donor rules could explain even if a writer
switched between them.

## Frozen evidence

**COMPLETE_ROLE_OPEN**. Each view passes the 25-group
and 200-novel-final support requirements. ZL has 258
novel finals in 40 groups and IT has 492 in 44.

| View | Distributed − suffix, novel finals | Suffix − shared, novel finals | Distributed − suffix, all words |
| --- | ---: | ---: | ---: |
| ZL EVA | −.1004 [−.2798,+.0676] | −.0701 [−.1563,+.0274] | −.0746 |
| ZL STA1 | +.0197 [−.1825,+.2179] | −.1076 [−.1976,−.0208] | −.0697 |
| IT EVA | +.0519 [−.1349,+.2271] | −.0478 [−.1277,+.0309] | −.0678 |
| IT STA1 | +.1258 [−.1093,+.3364] | −.0779 [−.1661,+.0102] | −.0752 |

Values are equal-group bits per complete word at supplied
width and role. All four primary ranges cross zero.
Across all noninitial words, suffix outscored distributed
in each view by the frozen margin, and shared had the
best point score in every view. Both role-sensitive
laws beat shared for the secondary all-final IT panel.
That result includes familiar words. Seven
held sign instances are mapped to the unseen bucket
across all representations combined. The saved exact
counts are 1/2 in ZL and 0/4 in IT.

No model passes joint generation adequacy. All twelve
view-by-law combinations underproduce final novelty and
adjacent edits. Observed final novelty is .385 ZL and
.311 IT. Even the largest simulated median in each
witness is .298 and .262. The observed adjacent-edit
range across the four views is .0447–.0625, compared
with simulated medians .0228–.0416. Cross-role exact
equality passes some ZL conditions and no IT condition.
Conditional score and simulated shortfalls do not
identify a writing process, language or meaning.

## Audit and closure

AUDIT_PASS, maximum delta 9.86e-16. The simulation
fingerprints and independent cross-role count formulas
agree. Native producer 53.03 seconds and auditor 65.40
seconds, both below 220 MB. The first invented fixture
exceeded the archive cap. It is preserved. The native-size
invented rehearsal passed before freeze. Both exact E008
TRAIN passes closed. No raw, protected, images or outside
source. Freeze b043232e92033abd53c15190ac2fe66e9d4602da.
[Protocol](../experiments/E1842_COMPLETE_ROLE_SPELLING_PROTOCOL.md)
and closure.
