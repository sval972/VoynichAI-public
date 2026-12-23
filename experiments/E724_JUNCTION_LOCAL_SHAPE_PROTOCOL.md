# E724 — Exact finite junction-local transformation shape on fixed source pairs

16 October 2026. Register before new alignments or locality counts. This is
a specified string-transformation relation on attributed DCS TRAIN pairs,
not a complete Sanskrit sandhi grammar, learned encoder or native decipherment.

ALL unchanged E723outer-token pairs are included. Complete unflagged, complete
reconstruction-key-present and incomplete classes stay separate. Do not choose
only the32unflagged changes. Incomplete inputs are NOT_EVALUABLE, not repaired,
zero-distance or incompatible. All534accepted source blocks/12layer differences,
one refused block and empty source remain as before; no prior/view refit.

Direction fixed: concatenate supplied child Unsandhied strings into input U;
target is parent written FORM. Component cuts are supplied ORACLE boundaries,
not inferred spaces or a recovered key. Literal Unicode codepoints, no NFC,
phonemic/syllabic interpretation, transliteration change or LEMMA substitution.

Allow standard unit-cost match/substitution/deletion/insertion paths. A match
costs0; every edit costs1. Eight fixed relation models, all reported:
- ID: no edit anywhere.
- I1/I2: edits only near supplied INTERNAL component cuts, radius1/2.
- E1/E2: edits only near OUTER ends of the whole input, radius1/2.
- B1/B2: union of internal and outer supports, radius1/2.
- UNRESTRICTED: ordinary Levenshtein reference over all positions/gaps.

For a cut at input gap k and radius r, editable input-character indices are
[k-r,k+r) clipped to [0,N); insertion gaps are [k-r,k+r] clipped to [0,N].
Outer cuts are0,N. Internal cuts are cumulative child-codepoint lengths excluding
the final sum. No moving cut after an edit: masks refer to ORIGINAL input
coordinates. This precisely defines a finite directed acyclic alignment graph.
No character alphabet restriction beyond the observed input/target strings.

Compute minimum allowed edit cost, EXACT number of minimum-cost operation
paths, and one deterministic witness (match,substitute,delete,insert priority)
when finite. Infinite incompatibility is JSONnull plus zero paths, never a
large finite penalty. Preserve path ambiguity; minimum cost is not a unique
linguistic analysis. Cellcap250000per pair/model returns CENSORED before matrix
allocation, distinct from INCOMPATIBLE. No increased cap after outcomes.

Report editable-character/insertion-gap counts, protected input characters and
fully-editable-source status. If all input characters are editable and any
insertion gap is allowed, arbitrary targets are reachable by deleting/reinserting;
explicitly mark UNIVERSAL_OUTPUT_SUPPORT. Such structural fits are uninformative
about junction locality. ID unchanged pairs are not new positive transformations.

Primary bounded hypothesis HJ2: B2 permits an alignment AT THE unrestricted
minimum cost for EVERY complete unflagged pair. One exact counterexample refutes
this precise rule shape; a censor makes a universal conclusion unresolved.
Also report existence of a nonidentical unflagged B2/global-min match with
at least one protected input character. Neither pass identifies a sandhi rule,
language, cipher or causal mechanism. Failures do not reject larger historical
families. All other models/status/source/kind cells remain descriptive.

Report counts by pair class and model: evaluable/censored/impossible/finite,
global-min attainment/highercost, minimum path ambiguity, universal-output
support and nontrivial protected-core fits. Keep full per-pair masks/cost/count/
witness and source pointer. First FIVE B2 failures in original source order per
pair class are illustrative fixed examples; do not select most convincing cases.

Scientific qualification: explicit edge cases and independent brute traversal
of ALL binary strings up to3characters, every editable-character subset and
every insertion-gap subset (17550questions). Include emptystrings, forbidden
core changes, insertion gaps, operation-count ties, radius/outer/internal masks,
source immutability and censor boundaries. Independent audit must not import
new module: replay all natural models with a forward shortest-path computation,
every witness/allowed operation/cost, exact path count and summary. Production
uses backward recurrence and first-priority witness. Both audit fixture oracles
and natural data retain source/group flags and unknown reconstruction semantics.

Freeze code before qualification/production and outputs before separate audit.
GuardedCPU expected1–3minutes per phase,600sphase/64MiBoutputs; checkpoint before
any follow-up, no GPU/Azure/install/network/image/reset/contact/publication.
No native/protected text, language/prior/key scoring or source replacement.
Do not broaden radius or masks after failure. Plain-language report required;
scope closes after this complete fixed grid, user roughly1%allowancegoal continues.
