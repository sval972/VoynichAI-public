# E035 design brief: coverage and contribution of existing raised-text annotations

2026-09-21. Design only, not frozen or run. E034 found that the already selected f85r1.12 am has an existing ZL <!raised> source comment. The model did not use that comment. No annotation-frequency or contribution result has yet been computed.

## Plain-language explanation

One especially helpful prediction involves raised writing. Is that an isolated example, or could this kind of writing explain much of the model's gain? Count the existing source annotations and measure their contribution using saved scores. An absent comment does not prove that writing is not raised, so this is an annotation audit, not a complete visual census.

## Proposed scope

Freeze a literal, case-insensitive 'raised' word match in IVTFF inline <! ... > comments, excluding prose headers/editorial metadata not attached to a locus. Use only raw ZL/IT training-locus records already preserved, and the four frozen E032 cohorts/eight panels. Keep all matched comments and source locations. Do not expand the vocabulary to superscript, abbreviation, elevated or other terms after seeing counts. Mark a whole locus as annotated when it contains a matching comment; do not guess which token a free-text comment modifies, except record the known E034 example without promoting that example-specific association to an automated rule.

Report source coverage before interpreting absences, and distinguish annotation availability from visual absence. Map exact source-locus IDs into saved E032 score rows. Decompose BASE-to-LINE and M2P-to-LINE saved bits between marked and unmarked loci; no refit. Recompute the predefined whole-text equal-folio and weighted contrasts with marked loci omitted as a descriptive sensitivity. Preserve lost folios/folds and original denominators; do not call this a new independent test or cleaned truth. Keep every configuration, source asymmetry and zero-count case. No E031 selected strata, new visual labeling, holdout text or language score.

Independent verification should reconstruct comments, membership and arithmetic directly from source records and saved losses. Test comment boundaries, case handling, empty comments, unrelated words and marker-free source rows. Pin code/protocol/inputs; write a plain-language report. If annotations are sparse or source-specific, stop attribution rather than assuming unmarked lines are clean controls. A separate generic-line versus base-specific-choice model comparison may follow under a new protocol; do not retune E032. E029 remains available.
