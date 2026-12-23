# E697 — Unanchored recovery on constructed known-source passages

## Plain-language explanation

**Question.** Can the program recover a hidden letter key when none of the
letter mappings are supplied and the word breaks are removed?

**Approach.** We encoded four fixed passages from the existing medical text:
short and longer passages at two locations. The program knew the alphabet and
the previously frozen context model, but received no words, dictionary, word
breaks or key entries. It ran a fixed search budget; answers were kept separate
until its outputs were frozen.

**Findings.** One longer passage is recovered exactly: all34 observed letter
mappings and all1,046 letter positions. The other longer passage has33/34
correct mappings and999/1,002 correct positions, but its one wrong mapping is
actually preferred by the model. Both short passages perform much worse.
This is a useful capability milestone on a control we constructed, and also
clear evidence that a high model score can favor wrong text.

**Limits.** This is not a Voynich reading or an authentic cipher solved without
known language assumptions. The source language, alphabet, model and encoding
family are supplied. The source work was already exposed DEVELOPMENT data.
The search is incomplete; even exact recovery does not prove a global optimum
or unique key. We recover an unspaced letter stream, not its word divisions
or meaning.

**Next step.** Close this fixed grid. Qualify a separate model that can consider
possible spaces without demanding dictionary membership, and test any proposed
improvement prospectively on new controls. Keep search failure and a model
preferring wrong text distinct; more search cannot fix a proven wrong preference.

## Registered design

[Protocol](../experiments/E697_UNANCHORED_KNOWN_SOURCE_PROTOCOL.md).
Frozen E695 M2 uses alpha1/10, preceding-two-character contexts, BOS/EOS/UNK,
and the same36-character alphabet. Its first20,000 source WORDs/834 joined
blocks/87,574 letters are unchanged. No prior/temperature/order tuning.

New seed697 opaque codebooks were frozen before parsing selected words.
Starts60000/80000 each use nested24/240-word windows, with one private codebook
per start. Raw WORD spans and original word cuts are preserved. The four letter
streams contain111/1,046/93/1,002 characters and26/34/26/34 observed units.
All fit the frozen alphabet; no replacement or expansion occurred.

Each observed unit maps injectively to one character. Unused letters remain
possible assignments. No unobserved cipher symbols are padded into the key.
There are zero supplied key entries. Knowledge of the alphabet/language model
is still substantial supplied information, not a discovered language.

Frozen E696 search uses8restarts×10,000 proposals per query, temperature5→0.05,
prospectively fixed floating-zero policy, frequency initialization then random
restarts, and exact rational ranking of retained candidates. Optimizer seeds
697000..697003 are separate from the encoder seed. No query shares key state.
All320,000 proposals, acceptance decisions and candidate records are retained.

## Results and diagnostic distinctions

| Window | Words | Correct observed mappings | Correct positions | Diagnostic |
|---|---:|---:|---:|---|
| 60000 | 24 | 13/26 | 70/111 | Search insufficient |
| 60000 | 240 | 34/34 | 1,046/1,046 | True best retained |
| 80000 | 24 | 1/26 | 3/93 | Model prefers wrong text |
| 80000 | 240 | 33/34 | 999/1,002 | Model prefers wrong text |

Counts describe each query's best retained observed-map class. Position matches
compare corresponding cipher positions; they are not edit-distance CER. The
nested controls are dependent, vary in observed alphabet/content, and are not
a causal sample-size experiment or a general success-rate estimate.

For first short passage, the true key has a strictly higher exact model score
than the best candidate found. This proves the fixed search did not reach a
candidate as good as the teacher; it does not show that truth is globally best.

For first long passage, the true observed key and unspaced text are best among
the retained candidates. Global optimality and uniqueness remain unproved.
No protected passage or source answer entered optimization.

For both second-location passages, wrong retained text has a strictly higher
exact score than truth. These are explicit witnesses that truth is not the
model's global maximum, independent of search completeness. Increasing search
cannot make a lower-scoring teacher the unique maximum of this unchanged model.

The second long passage differs only at the unit assigned true `غ` (U+063A),
which the preferred candidate maps to `آ` (U+0622). This affects three positions:
zero-based486/677/987. The full difference ledger is preserved without repairing
the source or adding an exception. No linguistic explanation is asserted.

## Independent audit and preservation

The audit reconstructs all480 unique selected WORDs from E651 lossless spans,
checks raw bytes, private codebooks, original cuts, encodings and teacher round
trips against E653-prepared inputs. Model/alphabet hashes remain frozen.
Every retained map, decoded string and exact rational score is independently
checked, as are teacher comparisons and mapping/position counts.

It also replays every saved proposal and acceptance decision using full direct
text-level log scoring rather than producer trigram-factor deltas. Final audit
completion and numerical discrepancies are bound in the machine-readable
summary below. All320,000 proposals agree; maximum log-delta discrepancy is
9.06e-13, within the frozen1e-9 check. The independent pass took about277seconds.
No tolerance change or candidate repair occurred.

Query outcomes,
all retained evaluations,
mapping differences,
independent audit.
The mapping-difference ledger is descriptive reporting after frozen evaluation,
not a new selection rule or search input.

All four production queries complete in about62 seconds of search/output work,
with no phase/storage censor or unprocessed query. The600-second phase limit
and256MiB artifact cap are unchanged. All guards are physically clean. No native
or protected text, new source, image, GPU, Azure, contact, publication or reset.

## Interpretation

Observation: the system can recover one long constructed continuous-text key
without supplied mappings, under known alphabet/language/model assumptions.
Observation: the same model strictly prefers wrong text on two other controls.
Inference: this establishes a useful limited capability and a separate model
adequacy problem. Hypothesis: explicitly modeling possible spaces may help,
but it requires new qualified code and prospective controls. No manuscript
language, physical glyph identity, word division or meaning is established.
This transfer grid is closed; no extra restart, cap or model rescue follows.
