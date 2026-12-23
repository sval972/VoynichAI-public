# E1502 — Learned productions trade overall probability for unfamiliar forms

5 November2026, cycle87blocks1–2. UNRESOLVED, AUDIT_PASS.
Freeze23908388e73d1a1e628b0549057edba66ba4ea16 before configuration/native reads.
Claim scope: WORD-FORMATION COMPONENT ONLY.

## Plain-language explanation

**Question.** Does learning how often each published grammar choice is used
help unfamiliar word forms, beyond simply allowing or rejecting each form?

**Approach.** Keep the complete normal-word structure fixed. Learn production
frequencies only from fitting groups, then compare with the original spelling
baseline and the membership-conditioned control. The two grammar models have
the same acceptance coverage, escape rate and probability outside the grammar.
They differ in how they distribute probability among accepted forms.

**Finding.** Learned productions improve unfamiliar-word scores over the
membership-only control in both witnesses, while losing severely overall.
Their unfamiliar advantage over the original baseline remains uncertain.
The learned generator makes too few repeats and variants. No model meets
the joint criterion. Acceptance and probability allocation are distinct issues.

**Limitations.** This is an adaptive TRAIN component test with related witnesses
and a source grammar historically developed from the manuscript. Complete
spellings and lengths were predicted, so gains may include length structure.
Every model still has the known word-order inadequacy from E1499. Structural
parses are not established morphemes, sounds, words with meanings or a language.

**Next step.** Park production-weight/prior/rule menus. Before proposing another
copying model, assess whether different words on a line share a specific
source-defined interior block more often than the exact word/position/length
frequencies predict, excluding repeats and one-edit neighbors. This is a
bounded candidate requiring prior-work/feasibility checks and registration;
no such statistic or new source/configuration access has yet occurred.

## Frozen word laws and predictions

Protocol `experiments/E1502_LEARNED_PRODUCTIONS_PROTOCOL.md`; analysis
`tools/E1502.py` and `tools/E1502_math.py`. BASE is unchanged B_z. HARD is
E1495's membership-conditioned B with its original coverage escape. PRODUCTION
uses exactly that escape but substitutes a grammar word law learned from unique
derivations. Each alternative receives one pseudo-count; every structural
alternative remains, including the originally zero-source-frequency choice.
No source numerical weights, examples or exception lists enter the model.

The fixed source grammar is acyclic and globally unambiguous, established by
equal source-derivation/DFA-distinct counts143124560075240085012includingepsilon.
Independent parsers agree on all fitted/scored forms and DFA membership.
Learned nonempty word probabilities normalize by1−epsilon; epsilon masses
range.006108–.009608ZL/.009194–.012779IT. Minimum accepted fitting class tokens
606/1500 exceeds the100gate. Held-out groups, query annotations, current
spelling and length do not enter fitting. Actual first MS word stays hidden.

Equal-group bits per original literal word,2000fixed-fit paired group resamples:

| Contrast | ZL_EVA | IT_EVA |
| --- | ---: | ---: |
| PRODUCTION−HARD, ALL |−.649680 [−.739984,−.554530]|−.514663 [−.563519,−.465025]|
| PRODUCTION−HARD, NOVEL |.250680 [.082473,.409113]|.159683 [.043784,.274400]|
| PRODUCTION−BASE, ALL |−.576315 [−.666864,−.479979]|−.475089 [−.519286,−.429762]|
| PRODUCTION−BASE, NOVEL |.158274 [−.042730,.346161]|.033683 [−.068403,.141720]|
| HARD−BASE, ALL |.073365 [.051265,.094280]|.039574 [.028284,.051071]|
| HARD−BASE, NOVEL |−.092405 [−.153660,−.034301]|−.126000 [−.160389,−.089727]|

Neither primary production-benefit nor inverse membership-preferred joint rule
passes: the signs differ by stratum. HARD−BASE point means reproduce E1495 at
reported precision; new bootstrap seeds/ranges do not replace the originals.
PRODUCTION−BASE pooled NOVEL means are−.027045ZL/+.008983IT, reinforcing that
positive equal-group point estimates are not established general gains.

The registered membership diagnostics retain1108accepted/192rejected ZL NOVEL
words and2035/522IT. Outside densities are identical PER CLASS; integrated
outside prequential scores can differ because earlier accepted words change
the profile posterior. No diagnostic subset rescues the primary comparison.

## Complete generation and the deliberate component boundary

Means of39completecohorts, equal groups. Repeats/variants per1000unordered tail
pairs; coverage per1000words; current per1000ACTUALtailjunctions with algebraic
endpoint correction. All populations remain; no generated string/cohort replaced.

| Witness/law | Repeats | Variants | Normal coverage | Current |
| --- | ---: | ---: | ---: | ---: |
| ZL observed |9.276|19.655|959.652|22.704|
| ZL BASE |5.999|10.485|867.583|.848|
| ZL HARD |7.346|12.163|959.027|1.558|
| ZL PRODUCTION |2.021|7.509|959.027|−.467|
| IT observed |9.843|17.847|950.875|21.118|
| IT BASE |5.967|11.215|882.171|−.676|
| IT HARD |6.749|13.118|949.331|−1.713|
| IT PRODUCTION |2.308|8.365|949.331|−.484|

All component generation checks fail jointly. PRODUCTION's repeat envelopes
[.846,4.897]ZL/[1.793,3.568]IT and variant envelopes[4.265,9.786]/[6.520,11.933]
are below observation. HARD/PRODUCTION coverage vectors match PATHWISE on
all88023generated tails, including identical escape draws. Thus the difference
is not a changed grammar acceptance frequency. Multi-match tails and boundary
covariance also remain insufficient in retained diagnostics.

All models are exchangeable within the sampled profile, so their ideal current
expectation is0. This known sequence failure was explicit before fitting;
even a component pass could not supply whole-text adequacy or a translation.

## Verification, sources and closure

Exhaustive finite grammars check epsilon, repeated nonterminals, ambiguity
refusal, independent parses, exact production counts/fractions, total word mass,
recursive/stack sampling, mixture prefixes and matched coverage/outside density.
Role/fold/query-label isolation and actual denominator checks pass. Native
maximum audit difference8.216e-14; all234cohorthashes/390seedplans/integer counts
agree. Rates independently recomputed; all2257lines/17676words/3857NOVELwords
preserved. DFA forward/backward relative mass error<=1.33e-16.

Exactly six new derived TRAIN passes and four owned-configuration passes are
closed. Original source, compiler/native scopes, weights/examples/exceptions
remain closed and unchanged. New checksum indexes were UNKNOWN; manual ties
to E1494 extraction/E1495 compiler established identity, not pristine status.
Pre-source metadata directory/digest failures remain in logs. Producer111.17s,
auditor108.61s, approximately17.45MB uncompressed each. No raw transcription,
webpage/cache, image, VAL, FINAL or provider TEST access.

This is a useful matched-control tradeoff, not an intermediate breakthrough
or evidence of a historical language. Park this fixed probability construction
without escalating to weight/context/exception menus.
