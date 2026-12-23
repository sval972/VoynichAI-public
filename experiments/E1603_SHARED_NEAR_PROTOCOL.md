_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1603 — Does a one-edit relationship survive a changed transcription?

The six-block review selected a native robustness question after E1599's
cross-reading nonpass and E1602's known historical counterexample. A
robust recorded relationship should often survive changed spellings at
the same aligned spans. A representation-sensitive relation may disappear
or turn into exact equality. Separate these outcomes from pairs whose
positions are uncertain in the first place. E1582's identical-block repeat
constraint remains closed and is a different endpoint.

## Exact TRAIN scope and universal mapping

Read the same exact E008 conversion one time per phase. Its recorded digest
history is UNKNOWN_IN_INDEX_COVERAGE, reconciled with E008, E1588, E1599,
E1600 and E1601 authored scopes. Retain all 682/1,575 strict records and
both source identities. Join only on exact common locus, page, group and
fold, for 679 lines. Preserve unmatched identities. Each source supplies
its own original word positions and grouped units. The first manuscript
word is excluded, consistent with the existing tail scope. No protected,

On each common line, calculate all global minimum literal edit paths of
the two joined tails, with equal cost one for a substitution, insertion
or deletion. No word division is used to optimize that path. A pair of
recorded word spans corresponds on a path if that path uses the diagonal
step at both their aligned starts and their aligned ends. The diagonal
can be a match or substitution. Internal steps may include gaps, so words
of unequal length can correspond. A one-codepoint span cannot certify
a correspondence with a longer span under this conservative requirement.
Any two correspondence events for a fixed word and distinct counterpart
are disjoint because only one diagonal can leave its start on one path.
Count qualifying paths by multiplying exact prefix, interior and suffix
counts. A correspondence is universal only if the count equals all
optimal paths. Preserve possible correspondence counts and the excluded
near pair positions. This certification reflects a fixed edit alignment
definition and does not establish the historical physical spans.

## Joint one-edit classification

Take all unordered within-line word pairs whose two position
correspondences are universal. In each witness separately classify a
pair as EXACT (equal literal words), NEAR (literal and grouped distance
exactly one) or OTHER. A grouped collapse of unequal literal words is
OTHER. The primary CHANGED_LITERAL stratum has at least one corresponding
word with different literal spelling between witnesses. SAME_LITERAL
is a diagnostic with both corresponding spellings identical.

The primary overlap is the fraction of pairs near in either witness that
are near in both, equally weighting physical groups with nonzero union.
Require at least 50 such changed-spelling pairs in at least 12 groups
before scoring. On nonpass retain all classifications, cohort counts
and mapping uncertainties, without group ranges or directional decision.
Otherwise report exact fraction and fixed 2,000 group resamples at seed
1603000. SAME_LITERAL uses 1603001, with no rescue role. Lower 95%
endpoint above .65 favors CORROBORATED_CHANGED_SPELLING_RELATIVES.
Upper endpoint below .35 favors REPRESENTATION_SENSITIVE_CHANGED_SPELLING_RELATIVES.
Else return unresolved. Thresholds distinguish retaining about two
thirds from retaining about one third. Related transcriptions and
adaptively used TRAIN are not independent confirmation. This does
not identify the better transcription, word family, language or meaning.

## Verification and limits

Exercise all optimal paths on tiny invented cases with unique substitutions,
repeated-sign ambiguity, grouping collapse and internal insertion. Use
independent forward/reverse interior counting, both actual gzip/JSON Lines
adapters and complete candidate comparison. Reject over 250,000 cells
per line or 15,000,000 total before graph analysis. Expected below a
minute per phase, hard caps 180 s, 512 MiB, 16 MiB encoded result and
4 MiB progress. Two new exact TRAIN passes, no retry, and preserve
original failures. Do not substitute a looser alignment if support fails.
