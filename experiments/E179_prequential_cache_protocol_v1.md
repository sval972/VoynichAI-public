# E179: Source-free causal length-cache normalization and exchangeability

## Scope and prior art

Qualify the [separate proposal](E179_design_brief.md) before any native prequential experiment. Ordinary cache models and Dirichlet/Pólya-urn identities are established ideas, not new algorithms or recovered meanings. [Kuhn1988 publisher record](https://aclanthology.org/C88-1071/) and [Grave/Joulin/Usunier2016 abstract](https://arxiv.org/abs/1612.04426v1) are preserved at their explicit consultation depth; the latter's continuous hidden-state cache is not the model implemented here. A Blackwell/MacQueen1973 bibliographic lead remains unread because the article response is not usable full text. This finite identity will be independently calculated rather than asserted from an unread source.

No manuscript text, pixels, feature archive, language corpus, CAL/nativevalidation/test/FINAL/unselected/author-test or acoustic data enters. The caller must provide a fixed normalized base q0(w|external length). The cache does not discover boundaries or fit q0.

## Frozen model and numerical contract

At each page/reset context, keep counts separately by literal token length. Predict current token BEFORE observing it:

q(w|L,past)=(c_past(w)+20*q0(w|L))/(N_past(L)+20).

Return prior count, bucket total, effective cache weight and stable negative-log2 probability, then update. No current-token/future-token leakage, prior future vocabulary count or cross-length/page state. No smoothing/strength/window search. Reset/new serialization context is explicit; alpha20 fixed. Zero base probability is unsupported for observed tokens and rejected; one-point bases and positive probabilities as small as2^-9000 are tested. Caller normalization is verified on finite grids and inherited from a future fixed baseline, not inferred from this cache API.

Token length1..256, no embedded whitespace/surrogates; finite base bits0..10000, concentration>0..10000 in generic code, at most1,000,000occurrences per length and10,000cached types per context. State format exact version/alpha/sorted length/token counts; reject invalid counts/lengths/duplicates/order/caps. Preserve strings without folding or normalization.

## Exact exhaustive grid

Three same-length vocabularies: ['a','b'] with base[1/2,1/2]; ['a','b','c'] with[1/8,1/4,5/8]; ['a','b','c','d'] with[1/10,2/10,3/10,4/10]. Enumerate every sequence length0..6:21normalization conditions/6681sequences. Separately enumerate all64external length templates of length6 using lengths1/2 and two words per bucket ('a','b' with[1/4,3/4], 'cc','dd' with[2/5,3/5]), then all64token choices/template:4096sequences/64normalization conditions. Total10777sequences/85conditions, no random selection.

Save every supplied sequence/template/base rational probability, all pre-update details, every prefix next-token probability sum, end state, log loss and exact independent rational reference. At each sequence midpoint serialize/recover the complete counts and require bit-identical continuation/endstate; reset checks preserve original snapshots.

Independent count-form product:

P(sequence|length template)=product over lengths L of [product over words w in L, j=0..c(w)-1 of (20*q0(w)+j)] / [product j=0..N(L)-1 of(20+j)].

This is order invariant within each length's word multiset, and across interleavings of length buckets. Hence this unbounded count cache cannot identify adjacency or historical writing order. Same-length shuffled totals must match even if individual prediction histories differ. A finite-window/decaying cache would require a separate registered model.

## Predictions and independent checks

All85exact rational normalization totals equal1; approximate prefix/total normalization error<=1e-12. Every10777sequence log loss agrees with rational count-form within1e-10; all same-count/template groups are order invariant within1e-10. All serialized continuations/endstates agree exactly. Independent verifier uses rational rising factors keyed by counts and reconstructs each prefix from history lists, rather than the cache implementation; no manuscript inputs or training. Thirteen source-free fixtures plus all grid cases must pass. Include extreme positive/one-point bases and rejection/cap/reset contracts; no numeric failure is silently clamped or rescued by excluding a sequence.

Expected local CPU1–5minutes/under10MB including verification, save/flush completed sequence records in immutable compressed ledger and condition summaries.20secondstorageguard; stop and notify on recurring storage errors. No GPU/Azure/publication/contact. Plain-language report and local commit. A separate native TRAIN-only evaluation must preserve E006base/views/developmentfolds and original support/exposure failures; mathematical success authorizes no semantic claim or held-out exposure.
