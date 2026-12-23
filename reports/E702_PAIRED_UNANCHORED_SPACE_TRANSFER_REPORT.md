# E702 — Paired unanchored search: near-reading and decisive failures

## Plain-language explanation

**Question.** Does considering possible word breaks help recover a completely
hidden letter key on new longer passages?

**Approach.** We encoded two new fixed240-word passages. Neither model received
letter mappings, word breaks or the answers. The continuous model and the
space-aware model used the same starting keys and random proposal streams,
with their budgets fixed before these passages were read. Predictions were
frozen before comparing with the source.

**Findings.** On the second passage, both preferred texts match1,117 of1,118
letter positions. Their one wrong mapping is identical, and both models score
that error above the true text. The continuous search did find the true key
among retained candidates, then preferred the wrong one. Neither model recovered
the first passage; a better-scoring true key exists than anything retained.

**Limits.** These are constructed controls with a known language/alphabet and
encoding family, not Voynich readings. Almost-correct text is useful capability
evidence, but it does not establish exact recovery or calibrated confidence.
Word divisions and meanings were not recovered here. More search cannot make
the lower-scoring teacher the unique maximum of either unchanged model on the
second passage. The first passage separately exposes a search limitation.

**Next step.** Close this fixed comparison, retaining both kinds of failure.
Test word-division accuracy separately with known letters, and test whether
frozen keys predict new passages with honest abstentions for unseen symbols.
Further model tuning or native application needs independent evidence.

## Prospective design

[Protocol](../experiments/E702_PAIRED_UNANCHORED_SPACE_TRANSFER_PROTOCOL.md).
Models are unchanged E700 BASE_CONTINUOUS_M2/WORD_SPACE_M2. New source starts
140000/160000 each contain240 unchanged E653 WORDs:1,023/1,118 letters and33/35
observed units. Seed702 private codebooks were frozen before parsing selected
values. All480 raw source spans and original cuts are preserved. The whole
work is already exposed DEVELOPMENT, not blind data or a newly decoded cipher.

Each model uses four restarts×4,000 proposals per window, fixed5→0.05temperature,
prospective1e-10 floating policy, and the same seed per window. This new budget
was chosen from source-free timing, not these outcomes. Both objectives receive
identical initial keys and random position/value/coin/temperature streams;
acceptance and visited states can differ. No dictionary, keyanchor, teacher,
wordcuts or encoderseed enters either search. Unused letters remain candidates;
unobserved cipher units are not fabricated.

BASE ranks retained candidates by exact rational score. SPACE uses fixed256-bit
conservative probability bounds and preserves possible best retained keys.
Overlaps are not ties. No global optimization or uniqueness claim follows.

## Outcomes

| Window | Objective | Correct observed mappings | Correct letter positions | Diagnostic |
|---|---|---:|---:|---|
| 140000 | Continuous | 7/33 | 344/1,023 | Retained search insufficient |
| 140000 | Space-aware | 2/33 | 239/1,023 | Retained search insufficient |
| 160000 | Continuous | 34/35 | 1,117/1,118 | Wrong text strictly preferred |
| 160000 | Space-aware | 34/35 | 1,117/1,118 | Wrong text strictly preferred |

Every query has one best/possible-best retained observed map, yet none is the
true map. This is uniqueness among saved candidates, not a correct or globally
unique decipherment. The true key appears among retained candidates only in
the second continuous query. A teacher not retained may still have been visited;
we do not claim a complete log of every decoded proposed text.

On the first window, every retained candidate scores below the teacher under
its own model. This establishes an insufficient retained search result, without
proving that the teacher is globally optimal. On the second window, one wrong
retained candidate is strictly above teacher for each model. Exact BASE scoring
and conservative SPACE bounds both certify that misselection.

Both second-window preferred maps replace true `آ` (U+0622) with `ؤ` (U+0624)
for unitW1_P37, occurring once at zero-based cipher position128. This is a
difference from the mechanically encoded source, not a linguistic judgment
about source accuracy. No spelling repair or exception is added.

These new controls do not show consistent improvement from the space-aware
objective. E700's local teacher-preference checks do not guarantee unanchored
recovery on other passages. Neither an entire language nor a cipher family is
excluded; the results concern these fixed models, sources and finite searches.
Earlier E697 exact1,046-letter recovery remains unchanged, as do its failures.

## Verification and preservation

Sixteen diagnostic-classification fixtures check true retained text, conclusive
wrong-score witnesses, lower-than-teacher search and unresolved overlaps. They
prevent an overlap from becoming a false exclusion or an exact tie claim.

Independent audit reconstructs all selected raw WORD spans, encodings, original
cuts and codebooks, verifies frozen E700 model provenance, every retained key,
string and score/bound, and all classifications. All64,000 proposals are replayed:
BASE by direct text scoring, SPACE by the independently qualified two-state
matrix/Fraction-grid checker. Both paired proposal streams/initial maps agree.
Maximum log-delta discrepancy9.10e-13, inside the frozen1e-9 check. No tolerance
change, rescue search or outcome-dependent correction.

Outcomes,
all possible-best keys/strings,
mapping differences,
independent audit.
The difference ledger is descriptive reporting after frozen evaluation.

The guarded search finishes in about419seconds; independent replay about260
seconds. All four queries complete, with no phase/storage censor. Truth bytes
may be read for integrity hashes; parsed labels are withheld from inference,
as clarified in E700. All guards physically clean. No native/protected text,
new source, image, GPU, Azure, contact, publication or reset. Fixed grid CLOSED;
no restart, model, precision, alphabet or window rescue.
