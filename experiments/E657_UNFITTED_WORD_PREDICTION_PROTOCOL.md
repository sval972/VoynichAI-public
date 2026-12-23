# E657: fixed-map predictions outside the fitting words

Outcome-informed DEVELOPMENT evaluation after E650/652/654/656. No solver rerun,
parameter choice or native decoding. Ask whether each of ALL67saved positive
partial maps predicts fresh word equations, without filling unassigned units.

## Frozen banks and scoring

Bank1: each case's complete original E590dictionary excluding ALL42intended
fitting word strings (deduplicate by literal string). This is UNUSED-FITTING-WORD
development material, not a hidden holdout: the dictionary was available during
the earlier search, and source work was already explored.

Bank2: for AR_LETTERS cases only, the entire E653FULLmedical vocabulary excluding
EVERYword in the old AR_LETTERS dictionary and all42fitting strings. Preserve
source counts/offsets; all new medical source words qualify, without frequency,
length, pattern or assignment filtering. This is NEW-WORK/OUT-OF-OLD-LEXICON
development material. The entire work is already exposed DEVELOPMENT, not an
independent test. Related versions must not be called separate sources.

Represent literal characters using unchanged E590unit_symbols/unit_inventory
bijection. Verify every old plaintext word mapping and fitting string equation.
If a word has characters outside that teacher inventory, retain it as
TEACHER_UNDEFINED; supply no invented teacher code. Otherwise teacher full key
defines the exact artificial ciphertext. A saved partial key predicts a string
ONLYwhen every word unit is already assigned; otherwise ABSTAIN_UNASSIGNED,
retaining missing units. Fully assigned predictions are EXACT or WRONG by
literal concatenation equality. Separately count wrong assigned units even
when concatenation coincides (non-UD ambiguity can hide a wrong map).
No default padding, truth-based fixing, candidate search or length learning.

Every bank/word/query retains original literal word, dictionary ID or medical
source references, numeric units, missing/wrong units, prediction/truth strings
when defined, and status. Include all67queries, with empty banks explicitly
reported. Summaries by original arm/view/style/k and bank: status counts,
fully assigned predictions, exact among predictions, exact among ALLeligible
words, and totals. Type weighting primary; medical original source token counts
secondary with denominators and no independence/significance claim. Never pool
unequal source words across queries as if independent manuscripts.

P1correctness: all words using exclusively correct assigned units must be EXACT;
all words with unassigned units must abstain, irrespective of oracle knowledge.
P2informed qualitative prediction: at least one map classified fully recovered
on original observed units will abstain or err on unused words due to previously
unobserved units. P2could fail and does not imply the control model is historical.
No required improvement score or native transfer gate from this descriptive study.
Forward prediction from KNOWNplaintext is not reading unknown ciphertext.
Inverse dictionary candidate decoding/ambiguity needs a separate protocol.

## Verification and execution

Freeze method/tests before bank outcome aggregation. Scientific fixtures include
unassigned units, wrong assignments, wrong-unit concatenations that accidentally
agree, unknown teacher characters, repeated letters, codepoint-preserving
no-normalization, empty banks, repeated fitting words and source token weights.
Qualify finite injective partial/full maps on2units/6nonempty binary codewords
against direct word concatenation for all nonempty unit strings length<=4.
Independent auditor imports no producer, reconstructs bank exclusion/source
mapping and EVERYprediction/status/denominator, including completeness of all67.
Freeze outputs before audit. Preserve any failed/censored run and partial files.

CPU <=600s/phase, <=256MiB output, stop/checkpoint after query via
cache/E657_STOP_AFTER_CURRENT_QUERY. Expected a few minutes; notify if bounds
need expansion. All files in project, physical disk guard required. Plain-language
report and local commit. No native text/image, GPU/Azure, publication/contact,
reset, E648rescue or source/dictionary mutation.

