# E1393 — The grouped distinct-count cue is inconclusive on unfamiliar words

Cycle 64 block 3. `UNRESOLVED`. Independent audit passed.

## Plain-language account

The earlier test found a small gain from using Currier A and B to predict how
many distinct grouped glyphs a word contains. We asked whether that gain
survives on spellings absent from all fitting groups. The models stayed fixed.
They received word length and line role. We used the complete spelling only
to decide whether to report a word in the familiar or unfamiliar subset.

The cue helped on familiar spellings in both transcriptions. On unfamiliar
spellings, its estimated gain was positive in ZL and near zero in IT, with
both ranges crossing zero. This leaves open how much the cue depends on
recurring vocabulary. The next study should ask whether adjacent words share
ordered fragments beyond what their glyph inventories predict. That targets
a different prediction about how nearby spellings are formed.

## Frozen evidence

The full-population means and pooled scores reproduce E1392's grouped
distinct-count diagnostic. Every scored word stayed in the original length
and line-role cell. A spelling counted as familiar if found anywhere outside
the query fold, including a different role or a group with uncertain Currier
annotation. Scores are CLASS minus POOL in equal-group bits per word.

| Population | ZL words / groups | ZL gain [range] | IT words / groups | IT gain [range] |
| --- | ---: | ---: | ---: | ---: |
| Unfamiliar | 1,011 / 39 | +.026092 [-.011819, .067621] | 2,454 / 42 | -.000498 [-.027867, .029555] |
| Familiar | 3,511 / 39 | +.022912 [.005311, .041841] | 10,988 / 42 | +.026561 [.010580, .043570] |
| All | 4,522 / 39 | +.018219 [.000779, .036340] | 13,442 / 42 | +.019741 [.003781, .036992] |

Both primary support gates passed. The unfamiliar A point gains were +.061944
in ZL and +.016058 in IT. The B points were -.031271 and -.027401. Pooled
unfamiliar gains were negative in both views. The familiar subset has a
different word mix, so these diagnostic scores do not establish that familiar
words caused the original gain. Off-fold novelty also allows shared smaller
fragments or repeated use within an excluded group. This falls short of an
intermediate breakthrough and supplies no language or reading evidence.

## Verification and closure

The producer rebuilt each off-fold vocabulary directly. The auditor used a
fold-presence mask for each spelling. Both reproduced the original grouped
counts and verified additive totals. Numeric ledgers preserve all 2,257 line
identities and novelty positions without recording spellings. Six derived
TRAIN passes closed under freeze `4fdccf778e`.
