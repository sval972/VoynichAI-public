# E2025 — Shared beginnings and endings both miss length-changing repeats

## In plain language

Could words on nearby lines reuse a piece of spelling
while filling in the rest independently? We tested
two rules. One shares the word ending and leaves two
leading units free. The other shares the beginning
and leaves two trailing units free. Both use the same
probability for each single complete word. We compared
their forecasts for all familiar words in each held
part, and checked how many related spellings they predict.

Both rules predict too few insertion and deletion
neighbors in each transcription and each way of counting
units. They also predict too many exact repeats in IT.
Sharing an ending forecasts typed IT better than sharing
a beginning. That advantage is unresolved in the canonical
units and neither rule reliably beats independent words.
The result narrows a condition for future models. A fixed
shared piece with a fixed number of extra units can never
raise insertion and deletion recurrence. The next proposal
lets a word retain the same piece with or without an extra
edge unit and predicts which length changes should increase.

## Held spelling forecasts

The two laws use the same familiar vocabulary, held
positions, first/interior/last roles and opposite-parity
familiar donor words. Individual complete-word probabilities,
including widths, are identical. The original ordered vectors
are scored once per eligible part. Both designs have the same
maximum sharing strength within each unit map and part.

| Transcription | Held familiar slots | Parts | Between-line different-role pairs | Groups | Parts with a score difference / groups |
|---|---:|---:|---:|---:|---:|
| ZL typed | 3725 | 99 | 30633 | 30 | 99 / 30 |
| ZL canonical | 3725 | 99 | 30633 | 30 | 99 / 30 |
| IT typed | 11085 | 150 | 220169 | 42 | 150 / 42 |
| IT canonical | 11085 | 150 | 220169 | 42 | 150 / 42 |

Seven ZL and nineteen IT familiar slots in the original
broader E1991 familiar count occur in parts without an
eligible different-role pair and are not scored. Both
unit maps in each transcription preserve all E2010
opportunities in the active parts. Every active part
has different projections on the viable candidate words
and produces a nonzero score contrast. All breadth gates
pass. Scores below are bits per familiar slot, averaged
within physical groups and then across groups equally.

| Transcription | Shared ending over IID | Shared beginning over IID | Ending minus beginning | Relative rule |
|---|---:|---:|---:|---|
| ZL typed | −0.0164 [−0.0455, 0.0234] | 0.0004 [−0.0429, 0.0730] | −0.0167 [−0.0477, 0.0082] | OPEN |
| ZL canonical | −0.0183 [−0.0450, 0.0156] | 0.0034 [−0.0426, 0.0798] | −0.0217 [−0.0697, 0.0131] | OPEN |
| IT typed | −0.0003 [−0.0132, 0.0117] | −0.0270 [−0.0393, −0.0157] | 0.0267 [0.0100, 0.0417] | POSITIVE |
| IT canonical | −0.0192 [−0.0317, −0.0071] | −0.0029 [−0.0348, 0.0480] | −0.0162 [−0.0728, 0.0161] | OPEN |

Typed IT is the only panel with a directional contrast.
The IT canonical contrast has an opposite point estimate
with its interval crossing zero. Neither contrast in ZL
is directional. The individual negative forecast checks
pass for the shared beginning in typed IT and the shared
ending in canonical IT. Two fits differing from each
other did not produce a consistent winner. The frozen
overall outcome is **OPEN**, with definite recurrence
mismatches for all three laws in all four panels.

## Held recurrence and the fixed-length restriction

Residuals are observed minus expected per thousand
cross-line, different-role pairs. Positive values mean
the rule predicts too few. The intervals are 2,000
whole-group resamples with fixed fits.

| Transcription | Law | Exact residual | Substitution residual | Insertion/deletion residual | Calibration |
|---|---|---:|---:|---:|---|
| ZL typed | Independent | 10.93 [3.30, 21.92] | 6.77 [1.70, 12.95] | 8.10 [1.72, 16.51] | MISMATCH |
| ZL typed | Shared ending | −0.83 [−8.23, 10.61] | −3.29 [−9.00, 2.92] | 8.53 [2.03, 16.53] | MISMATCH |
| ZL typed | Shared beginning | −8.33 [−15.90, 2.45] | −1.34 [−6.92, 5.07] | 8.48 [2.17, 16.99] | MISMATCH |
| ZL canonical | Independent | 10.93 [3.31, 22.93] | 18.24 [7.63, 31.47] | 8.33 [1.95, 16.56] | MISMATCH |
| ZL canonical | Shared ending | −1.65 [−8.95, 9.37] | 3.33 [−7.59, 15.48] | 8.80 [2.29, 17.55] | MISMATCH |
| ZL canonical | Shared beginning | −5.79 [−13.25, 5.85] | 2.84 [−7.83, 17.05] | 8.77 [2.51, 17.24] | MISMATCH |
| IT typed | Independent | 5.89 [3.48, 8.57] | 7.15 [4.08, 10.73] | 9.31 [6.09, 12.59] | MISMATCH |
| IT typed | Shared ending | −4.43 [−6.96, −1.86] | −2.16 [−5.15, 1.33] | 9.74 [6.61, 13.07] | MISMATCH |
| IT typed | Shared beginning | −10.78 [−13.35, −8.08] | −1.14 [−3.97, 2.41] | 9.67 [6.56, 13.05] | MISMATCH |
| IT canonical | Independent | 5.89 [3.54, 8.57] | 20.00 [12.19, 31.03] | 8.39 [5.11, 12.09] | MISMATCH |
| IT canonical | Shared ending | −5.77 [−8.32, −3.33] | 5.99 [−1.61, 16.62] | 8.83 [5.59, 12.53] | MISMATCH |
| IT canonical | Shared beginning | −8.03 [−10.64, −5.30] | 4.90 [−2.99, 15.56] | 8.79 [5.64, 12.32] | MISMATCH |

Both sharing laws raise exact recurrence above the
independent forecast. They overshoot the observed exact
rate in IT. Neither sharing law matches all three
rates. Positive insertion/deletion residuals clear the
frozen practical and deletion rules throughout.

The design's fixed retained length accounts for a
limitation noted before opening the result. For ordinary
words, equality of retained pieces means the same full
length because both words drop exactly two units. Short
words use a separate whole-word identity. Every one-indel
pair therefore has a different retained piece in the
corresponding unit map. The positive same-piece term in
its covariance is zero. For an activity strength drawn
independently of the shared piece, changing that strength
cannot increase indel rates relative to independent words.
The verified expectations strictly decrease for all 270
ZL and 435 IT different-role cells in each map and law.
Existing typed lifts in E1991 made this joint calibration
target unattainable for the frozen structure. The new held
forecast contrast still exercised both productive rivals.
A strength-only follow-up cannot address this restriction.

The results assume the given geometry, familiarity, role
and donor-conditioned word laws. They preserve separate
witnesses and reversible unit maps. Related transcriptions
and adaptive TRAIN reuse limit independent confirmation.
The score concerns spellings under supplied line geometry.
Language, decipherment and a certified intermediate
breakthrough remain unestablished.

## Verification

The two passes closed at
`649e6ef65c28841f1e4058c0ec9ae6480aa4864f`. The numerical
audit agrees within 1.14e−13 with exact opportunity,
identity, packed independent counts and decisions.
Additional output-only verification reconstructs every
group, all calibration and score ranges, 2,000 resamples
per endpoint and the width-lock direction. Producer
120.86 s, auditor 362.55 s. The audit ran longer than
the five-minute estimate and stayed within the declared
600-second cap. Working set below 112 MiB. A fixture
syntax issue and extra final blank line were corrected
before actual access. The final whitespace normalization
was checked against the unchanged analysis syntax tree.
Both exact TRAIN passes close with no retry or protected access.

[Protocol](../experiments/E2025_PROJECTED_SHARED_BASE_PROTOCOL.md) |
Closure
