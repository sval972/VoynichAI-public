# E1493 — Known-word exceptions with unfamiliar component densities held fixed

5 November2026, cycle84block2. Prospective six-pass derived TRAIN study.

## Plain-language question

E1491 favors productive spelling over a familiar-word-only model. Does a layer
of familiar-word exceptions nevertheless improve the productive model? Hold
each unfamiliar word's probability within each profile fixed, so improved
unfamiliar forecasts can only come from better line-profile inference.

## Inputs and fixed observation

One new producer and auditor pass each on the exact E1165 ZL_EVA/IT_EVA TRAIN
frames and E1142 derived annotation frame, unchanged hashes/roles/folds and
E1480 exact joins/fitting support. Other-fold fits only, hidden first word and
query label, supplied tail count, predicted complete spellings and lengths.
All original rows/words/groups remain; NOVEL absent from other-fold vocabulary.
Original800novel/25group support in both views before scoring/generation.

Same known source histories/manual completed review as E1491 and decision.
Reused TRAIN, related witnesses, no pristine claim. No old native phase,
source/cached body, raw, images, VAL/FINAL/providerTEST or scope expansion.

## Proper finite exception law, with no new strength

Let B_A/B_B, pi and Q be exactly E1491's productive laws. Let V be all fitting
word types, including uncertain-label groups in pooled V. Set raw known-word
odds o(w)=(n_A(w)+1/2)/(n_B(w)+1/2). Define
M_A=pi sum_(w in V) B_A(w), and similarly M_B=(1-pi)sum_V B_B(w).
Find b such that sum_V Q(w) logistic(log(o(w))+b)=M_A.
This is a finite positive monotone sum. Same[-128,128],200bisection maximum,
absolute residual<1e-12, no bracket/smoothing/grid repair.

For known w define C_A(w)=Q(w)r_b(w)/pi and
C_B(w)=Q(w)(1-r_b(w))/(1-pi). For unfamiliar w define C_z(w)=B_z(w) exactly.
The finite calibration makes sum_V C_z=sum_V B_z; therefore each C_z is proper,
and the complete marginal pi C_A+(1-pi)C_B=Q everywhere. Both laws have the
same known/novel mass in each class, word marginal and prior. This is an explicit
known-word override version, not a proof of all residual lexical information.

EXCEPTIONS draws one class per tail and then C_z words. GLYPH draws B_z words;
IID draws Q independently. Sequential full densities integrate the single
class through each tail. No current word selects its own profile; computing
its proper emission density is allowed, not query-conditioned fitting.

Generate EXCEPTIONS by Q rejection: known-word acceptance r_b(w) or1-r_b(w),
unfamiliar acceptance pi_z B_z(w)/Q(w). Expected acceptance pi_z. A numerical
positive log-gate <=1e-12 may be clamped to0 with its maximum stored; a larger
violation fails. No other probability repair. Proposal cap10000, word128glyph
cap and full incomplete-cohort preservation as E1491. No replacement.

## Reused computation, verification and exact budgets

Call only E1491 pure view/fitting/math helpers inside a wrapper with its gate
constructor temporarily set to the owned EXCEPTIONS class, restored in finally.
The wrapper supplies each fold's unchanged pooled vocabulary by its exact
class-count digest; duplicate digests must name identical vocabularies. This
retains uncertain-label-only fitting types in V without imputing class counts.
Record constructor/output-name mapping explicitly. Never call an old native
main/verifier. Rename LEXICAL/glyph_lexical/lexical_iid to EXCEPTIONS/
glyph_exceptions/exceptions_iid; all other score/generation logic unchanged.
Use seeds1493000+10000*viewindex; inherited cohort seed adds1000*fold+draw.

Owned finite checks must verify complete component normalizers, exact commonQ,
known-class mass equality, pointwise unfamiliar B_z equality, changed familiar-
prefix unfamiliar forecast, identity-blind negative control, A/B relabeling,
direct/sequential prefix products and independent rejection replay. Reuse
qualified unchanged base helpers; auditor independent local-law fits, summation,
root stopping, direct prefix products and rejection decisions. Strict full
result comparison<=1e-10 including certificates, hashes and integer records.

Register code/bindings/checks then commit; currentHEAD and committed bytes
must match before native access. Exclusive started/journal,600seconds/phase,
64MiBoutput+16MiBprogress. Each allowed input once per phase. Original failure
and every partial preserved, unused phase passes retired with no rerun/backfill.

## Primary outcomes and interpretation

Inherited E1491 score criteria, equal-group bits per original tail word and
2000paired fixed-score group resamples. GLYPH or EXCEPTIONS must beat both
others with mean>.01 and positive lower95% endpoints in ALL/NOVEL/both views.
Otherwise UNRESOLVED. No pooled/subgroup/known-only rescue. A winner is
SUPPORTED only if repeats and one-sign variants both pass inherited39cohort
envelope and2per1000margin criteria in both views, otherwise PREDICTIVE_ONLY.

A novel gain here is about inference from preceding known words, because novel
component densities are invariant; it is not new vocabulary generation. Failure
closes this override version, not all dictionaries, morphology or language.
No language, meaning, physical alphabet, historical generator or intermediate
breakthrough from fit alone. Interpret/close/commit, then select the next
justified action; no lexical-strength or source-rescue grid.
