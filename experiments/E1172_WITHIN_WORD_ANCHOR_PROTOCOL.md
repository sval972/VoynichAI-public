# E1172 — Current-word initial anchor versus a matched recent register

31 October2026 cycle17block5. Prospective adaptive TRAIN conditional prediction.

## Question, limits and sources

LOCAL uses the last two glyphs plus position/role. ONSET additionally remembers
the current word's first glyph. RECENT instead remembers its third-previous
glyph, giving a sliding three-glyph window. Both added variables have the same
fixed25-symbol domain; actual fitted context/cell counts and coverage must be
reported, not called equal effective complexity. A word-scoped anchor predicts
ONSET over both controls on all eligible events AND unfamiliar whole spellings.
Simple local recency or lexical reuse need not meet that conjunction. Success
would support this bounded conditional implementation, not grammar/language or
causal physical units. Failure is not conditional independence or a rejection
of all within-word memory.

One NEW producer+auditor read/hash/decode pass/file:
results/E1165/v1/ZL_EVA/frame.json.gz,
SHA5fa1f5af7e1fbd2780a3257f7e070f35063bf9006af088bbf8bc8cdb2b4fc22c;
results/E1165/v1/IT_EVA/frame.json.gz,
SHA420a1d9b40f2d567a3162ed66ba65b7e21359dbf8f193939e144707b6722b72b.
Known-SHA histories/manual authored closures reviewed before registration;
UNKNOWN does not prove firstuse. Old E1165/66/69passes remain closed. Original
E1169query access never activated, not transferred here. Exclusive phase/source
marker, same-byte SHA before one decompression,16MiB compressed/64MiB decoded.
Use only source_index,locus,page,group,fold,line,K,glyphs; predecessor_locus and
old source bindings not followed. Full682/1575strict TRAINlines/43/45groups,
2257lines/19933words; retain every original word/line/group/fold and all failures.
No old input verifier, raw teacher/E007/E030, protected VAL/FINAL/providerTEST,
STA, images, external source or original model/profile fit. Native uses no
E1151parameter bundle; preprotocol alphabet-only parameter-container inspection
is documented, not represented as query-data access or a source-free action.

## Events, fixed models and fitting

Alphabet exactly E005's `abcdefghijklmnopqrstuvxyz` (25). No new unit map or
query-alphabet fit. For each unmodified space-delimited word and zero-based
glyph index j>=4, target=word[j], local=(word[j−2],word[j−1]), onset=word[0],
recent=word[j−3]. Thus target is fifth or later and both register locations
are outside the local pair; at the fifth glyph onset and recent refer to first
and second respectively. No earlier-position substitute. Short words have no
target; preserve their identities/disposition, never treat them as correct scores.

Position tuple P=(FIRST/INTERIOR/LAST word role in supplied line, min(j,6),
min(wordlength−j−1,2)). Full wordlength, line membership/count, role and earlier
word glyphs are SUPPLIED, not predicted. Both position bins are fixed. This
controls known end proximity and past position; no EOS/word-length/first-word
or free-generation claim. Every future glyph event is categorical on the same
25units. Do not label their product a whole-word generative likelihood.

For each original heldout fold separately, fit ONLY otherfold event counts and
all their complete-word type identities for novelty. No query-group event or
type enters that fit. Hierarchy with fixed backoff20 throughout:
U pooled glyph counts plus1/2 peralphabet;
P counts(position tuple) backoffU;
M1 counts(P,lastglyph) backoffP;
LOCAL counts(P,lasttwo) backoffM1;
ONSET counts(P,lasttwo,onset) backoffLOCAL;
RECENT counts(P,lasttwo,recent) backoffLOCAL.
For every row p(u)=(count(u)+20parent_p(u))/(rowtotal+20); all distributions
positive/normalized. No pruning, floors, smoothing/context/role search, fitting
word frequency mixture or latent class. Save all count tables, fitting groups,
fit word-type lists, target probabilities and event identities. Fixed foldgroup
assignments retained, no original teacher/profiles refitted.

NOVEL means exact unmodified complete target word absent from ALLword types in
that source's otherfold fitting lines, including shorter words. The label uses
target identity only for this predefined evaluation mask; it is never a feature
or a selector of a different model. ALL includes familiar and novel. No unseen
base, prefix trimming, distance, threshold or alternate mask after outcomes.

## Support, outcome and uncertainty

Before any model score/gain: BOTHviews ALL>=1000events across>=20groups;
NOVEL>=250events across>=10groups; every fold has fitting events. Failany=>
UNASSESSABLE_SUPPORT/no target probabilities/gains/ranges. Save all support,
short-word/zero-target groups, novel and familiar counts. No weaker gate/mask.

Primary pooled conditional gain ONSET−LOCAL>=.01bits/event AND ONSET−RECENT>=.005,
both with fixed physical-group bootstrap lower>0, in ALL AND NOVEL, BOTHviews.
All original groups included; zero-target groups have eventcount0/loss0,
remain bootstrap opportunities; do not impute a per-event score for them.
Bootstrap2000group-index resamples with original group sample size, PCG64seeds
1172000/1172001; SAMEindices for both masks/contrasts. Recompute summed bits /
summed event count each draw; all-zero denominator=>CENSORED/no redraw.
Linear2.5/97.5percentiles, fixed-score/no refit, not population CIs or historical
model probabilities. Record all donorindices/draws, all groups/folds and losses.
UNSEEN_WORD_ANCHOR_CRITERION_MET iff all8contrast criteria hold; otherwise
ANCHOR_CRITERION_NOT_MET. No favorable ALL-only, known-only, oneview, equalgroup,
position, endpoint or threshold rescue. Related witnesses are robustness, not
independent historical replication; no breakthrough without prospective/prior-art
evidence standards.

## Checks, caps and completion

Reuse established normalized categorical hierarchy/E005/006/1107conventions and
source I/O; no new generic framework. Scientific checks: normalized exact rows/
unseen fallback; positional off-by-one/onset-recent distinction; onset-only and
recency-only invented controls; future-word novelty never enters fit/features;
source/group/fold/short-word/duplicate barriers; exact independent count/probability
reconstruction; bootstrap weight/denominator/conjunction controls. Audit rebuilds
features/counts by separate loops/tuple layouts and rational row recurrence,
compares every fitted table, target probability, membership and bootstrap draw.
Shared underlying source/PRNG/log primitive explicit; numerical log tolerance1e−10
bits, integer/Fraction/source identities exact. Software agreement is not paleography.

Before native freeze code/protocol/metadata/qualification/localcommit. Invented
19933wordfullsize fit/score/bootstrap timing required; admission240s/phase,
hard300s128MiB, expected<=2min/phase; notify before potentially long native.
Forecast1.5*(timed fullsize work+30) <=240, maxprojectedJSON128MiB. No source
pilot. Preserve qualification/native originals, complete/checkpoint each view,
no retries/cap changes after failure. Reports plainlanguage, newpassesclosed0,
update state/session/registries/localcommit then cycle17six-blockreview/continue
while allowance remains. No push/publication/contact/cloud/install/reset/purchase/
scheduled resume. Exact study/model/role/memory/position/mask/gate/margin grid
closes on outcome; a new operator name cannot justify a rescue.
