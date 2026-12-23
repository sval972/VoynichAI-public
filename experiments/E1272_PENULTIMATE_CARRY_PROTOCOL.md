# E1272 — Does an ordinary space carry two glyphs of context?

4 November 2026. Cycle 40 block 2 decision and protocol.

Select a direct test of the previous word's penultimate glyph on
the next word's first glyph. Izumo's ordinary boundary retains
only the final glyph, with age reset. A two-glyph carry can add
specific local predictive information. E1107 found no reliable
gain from sparse complete-word tables or a remote ending after
the immediate context. E1188 tested previous length on stopping.
E1266–67 fixed both junction glyphs and changed which intact word
occupied a position. E1243 used later glyphs of the target word.
None of those comparisons isolates the second retained glyph
when the actual junction is predicted. Park another line-break
comparison given E1271 support. Park whole-word predictor refits
given E1107/E1176. Read prior evidence from E104–108 as context
for y and q, with those exact designs and tuning scopes closed.

Use only the E1165 EVA TRAIN frames, one pass per file and phase.
Both hash lookups miss bounded coverage. Reconcile exact reuse
with E1182, E1243 and E1271. Preserve grouping, roles, separate
witnesses and E1182 external-fit group exclusions. No raw text,
image, external or protected input. Each eligible event is an
ordered triple of consecutive words A,B,C within one admitted
line. A and B must both have at least two grouped glyphs. Target
is the first glyph of C. Supplied context is B's final glyph,
the two lengths of B and C capped at three, and whether C ends
the line. Keep every eligible event and all exclusion identities.

Fit off fold. In each context let P be the empirical categorical
frequency, U the off-fold overall frequency with a half-count per
alphabet glyph, and R=(nP+20U)/(n+20). EDGE is .75R+.25P, with U
fallback for unseen context. NEAR replaces P with the empirical
frequency in the cell for B's penultimate glyph. FAR uses the
same replacement for A's penultimate glyph. Both back off to EDGE
for an unseen cell. For each supplied context and each feature,
averaging its law over the off-fold feature frequencies recovers
exactly EDGE. This holds the strength of the update and the
pooled prediction constant. The one-glyph carry predicts no
benefit from either feature. Two-glyph carry predicts NEAR beats
both rivals. FAR distinguishes a localized gain from equally
predictive older context under the same update. These models do
not cover all ways to retain earlier word information.

Before any aggregate scores, require at least 400 targets across
20 groups with both feature counts at least five off-fold, and
at least 200 such targets across 15 groups with differing NEAR
and FAR vectors, in each witness. On failure report
UNASSESSABLE_CARRY_SUPPORT. Otherwise score every eligible target,
including fallback and identical cases. Use equal-group bits per
target, 2,000 paired draws and seeds 1272000/1272001. A law wins
if it beats both rivals by more than .01 and both lower ranges
are positive in each witness. Otherwise UNRESOLVED. Report all
pairwise effects and support, with no lag, feature or strength
search. Line position and length are supplied. Lexical selection,
spelling convention and production memory can yield similar
predictions. Related adaptive TRAIN views cannot establish
a causal rule, language or decipherment.

Check exact mixture identity, source and line barriers, indexing,
fold isolation, both gate paths and receipt serialization with
owned data. Use a second count construction and exact rational
mixture in the audit. Validate both real metadata preflight paths
before the freeze. Forecast under one minute and 16 MiB per local
phase, caps 300 seconds and 16 MiB. Preserve partials and retire
unused passes on failure.
