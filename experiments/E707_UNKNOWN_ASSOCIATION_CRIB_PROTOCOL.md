# E707 — Exact shared-key clues with uncertain label/offset association

Motivation: E650/E480/E663 show conditional value and false precision from
supplied known-word/row links. LR085–090 supplies a documentary candidate but
no independent physical caption/object truth. Qualify keeping associations
unknown rather than assigning the preferred label before solving.

Source-free only: opaque row-unit sequences, known finite plaintext alphabet,
one-to-one literal unit-to-single-character substitution, proposed word forms,
and either all row/offset positions or an explicit placement subset. Each clue
chooses exactly one form/placement. All clues share one injective key. Distinct
row assignment is a supplied optional assumption, not a default fact about
images. Overlapping spans allowed when the same key supports them. A substring
match does NOT assert a word boundary, name role, object binding or meaning.

Return every compatible partial map and every supporting clue/form/location
assignment when complete. Uncovered observed units stay unknown. Different
partial maps can have overlapping full-key completions: never sum completion
counts or call the partial-map count the number of distinct full keys.
Even a unique partial map does not certify the clue, complete key or meaning.

Use a stack-based complete placement/unification search; cap100000poppedstates
per finite case. Preserve all leaves and the full pending frontier at a node
limit; any censor remains UNRESOLVED even if one map is found. No key padding,
LM/dictionary/ranking, arbitrary placement selection, spelling normalization,
teacher-assisted inference, cipher expansion, NULL/COPY or historical inputs.

Predictions before execution: P1 all512 seed707 finite questions (alphabet2–4,
1–2rows of1–5units,1–2clues with1–2forms length1–3) agree with independent
full-injective-key enumeration and substring/assignment products; P2 removing
placement restrictions cannot remove compatible full-key completions; P3 explicit
examples preserve same-pattern wrong-word fits, a globally inconsistent clue
pair, duplicate-spelling provenance, unknown-row ambiguity, and a single partial
map with multiple full completions. Censors may not masquerade as exclusions.

Register before module/test/generator work. Freeze module, >=12correctness
fixtures, generator and independent full-key oracle before execution. Main
512questions plus fixedexamples; no outcome-conditioned additions, tuning or
larger native run. Hard10minutephase/128MiB generated-output cap; checkpoint
perquestion. CPU only, expected seconds to a few minutes. Any cap saved not
rescued. No images/network/native/protectedtext/corpus/training/GPU/Azure/
contact/publication/reset. All files local. Independent retained-output/source-
free correctness audit, plain-language report/localcommit. STOPDisk154/NTFS140.
Keep user stopping target slightlybelow30%refreshedallowance (last31%remaining).
