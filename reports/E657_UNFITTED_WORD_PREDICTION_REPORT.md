# E657: fit-word recovery does not ensure prediction of other words

## Plain-language explanation

**Question.** Can the saved control keys correctly predict words outside the
42examples used to constrain them?

**Approach.** Keep all67positive saved partial keys exactly as returned. For
every original dictionary word absent from the fitting examples, use the known
generating key to create its correct artificial ciphertext. Ask the saved key
to produce that string without filling any missing assignments. Missing
characters cause an explicit abstention rather than a guess.

**Findings.** None of the67keys predicts the entire unused-word bank correctly.
Across repeated query/word pairs there are109641exact predictions,8369wrong
predictions and17026abstentions. The exact fraction among all eligible words
varies from51.9%to89.3%per saved query. These totals reuse words across keys;
they are not independent observations or a manuscript decoding accuracy.

Even the62keys that recovered all characters actually present in the42fitting
words produce4326wrong equations and14450abstentions on other words. Their
assignments to characters never used in the fitting words were not established
by the observed-key recovery score. Three compatible-but-incomplete keys and
two explicitly conflicting keys remain distinct.

**Significance.** This supplies a concrete reason to demand new-word predictions,
character coverage and honest abstention. A perfect score on the characters
seen in the fitting text does not establish a key for the whole alphabet.
The earlier finding that correct word clues help recovery still stands; this
study exposes its practical limit rather than changing the earlier answers.

**Limitations.** These are constructed ciphers over English, Latin and Hebrew
dictionary views, with known plaintext supplied to this forward prediction
test. It is not reading unknown ciphertext, and does not identify Voynich's
language. The dictionaries were available during fitting and are DEVELOPMENT
data, not independent hidden tests. There are no returned Arabic keys among
these67positives, so the preregistered new-medical-work bank has zero eligible
queries. We do not substitute teacher keys to manufacture a medical result.

**Next step.** Test the inverse reading question: for fresh artificial ciphertext,
how many word candidates remain when missing assignments and ambiguity are
handled correctly? Separately prepare fresh medical controls rather than
pretending this study measured transfer to the medical source.

## Complete fixed-key scope and counts

|Original clue arm|Positive saved queries|Repeated unused-word equations|Exact|Wrong|Abstain|
|---|---:|---:|---:|---:|---:|
|A0|8|17212|15206|0|2006|
|A1|19|37344|30477|2113|4754|
|A2|20|40240|31979|3128|5133|
|A3|20|40240|31979|3128|5133|

A0/A1/A2/A3have0/1/2/4correct word identities in the earlier E650search.
This table conditions on each arm's positive returns and has unequal case
coverage; comparing its pooled accuracy as a fair causal clue effect would be
incorrect. In particular, A1/A2/A3admit harder and sometimes alternate keys.
All original fits, time censors and negative controls remain unchanged.
There are26English,30Latin and11Hebrew query/bank records, no Arabic. All
135036word equations have defined teacher inventories and independently verify.

The62fully recovered-observed-unit keys have101780exact predictions,4326wrong
and14450abstentions. The3compatible-but-incomplete cases have4857/2013/1818;
the2contradicted cases3004/2030/758(exact/wrong/abstain). Queries overlap across
arms; these are descriptive totals. No exact prediction hides a wrong bound
unit in the checked banks, although a scientific fixture proves that such
coincidental concatenation agreement can occur under a non-UDcode.

All62observed-recovered queries fail to predict at least one unused word:
P2PASS. P1's correct-assigned-unit guarantee passes every applicable equation.
Abstentions retain all missing units; wrong predictions retain all differing
assigned units. There is no oracle repair, arbitrary padding or key search.

## Qualification, sources and preservation

All10scientific fixtures and38700finite predictions (1290partial/full-key
pairs times30nonempty words) pass a direct independent concatenation audit.
Every bank exclusion, literal source-character/unit mapping,42original teacher
equations, saved partial map,135036word results, denominators and source counts
replays independently without importing the producer. Code and outputs freeze
at their declared stages. Four monitored stages finish with no physical errors.

Original E590/E644dictionaries and E650keys stay unchanged. E653medical source
remains entirely DEVELOPMENT; new-work prediction is NOT EVALUATED because
there are no eligible Arabic positives. Empty eligibility is not a negative
language result and supplies no evidence of medical-source success or failure.
No native text/image, GPU/Azure, publication/contact, reset or closed-gate rescue.

[Protocol](../experiments/E657_UNFITTED_WORD_PREDICTION_PROTOCOL.md),
per-query summaries,
independent audit.
