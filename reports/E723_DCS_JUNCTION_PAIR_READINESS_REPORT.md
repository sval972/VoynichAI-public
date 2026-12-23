# E723 — Written/unsandhied pairs exist, with extensive reconstruction flags

16 October 2026. Fixed exposed external TRAIN source inventory. No language
identification, phonological effect estimate or native encoding model.

## Plain-language explanation

**Question.** Could a writing system change word forms when words meet, and
do our retained Sanskrit controls provide paired examples for studying that?

**Approach.** Keep the corpus's written strings, analyzed components and
unsandhied forms separate. Inventory every available pair in the fixed training
sample, without substituting dictionary stems or changing existing text views.

**Finding.** Paired representations are available, but most carry a reconstruction
flag that the retained documentation does not define. There are 356 complete
unflagged written-token pairs, 2,383 complete flagged pairs and four incomplete
pairs. The unflagged set contains 32 pairs whose written string differs from
the concatenated supplied unsandhied forms.

**Why it matters.** A written token need not equal one dictionary word, even
in an understood language. This is a reason to test a precisely stated
junction mechanism, rather than assume literal word-by-word substitution.
It is not evidence that Voynich is Sanskrit, that it uses sandhi, or that every
source difference is caused by a phonological rule.

**Limits.** These are provider annotations and edited representations, not
independently checked ancient handwriting. Reconstruction, compounds, analysis
choices and character conventions may affect the pairs. Missing flag semantics
and uneven source support remain explicit.

**Next step.** Keep the source layers frozen. A separately registered finite
junction-local transformation check can ask which pairs fit an explicit
restricted rule shape, retaining flagged/unflagged/incomplete outcomes. Do not
refit the earlier Sanskrit prior or apply a new mechanism to native text yet.

## Source and annotation scope

The [protocol](../experiments/E723_DCS_JUNCTION_PAIR_READINESS_PROTOCOL.md)
uses all eight unchanged E511 TRAIN chapters and all accepted E515 projections
at creator commit8aeed5a1343d0e48b64eb32af8c00e8c6eb29359. The pinned README
distinguishes space-bounded FORM strings, analyzed components and partially
available Unsandhied forms, explicitly calling the latter a padapāṭha version.
The README does not define UnsandhiedReconstructed. [Pinned documentation](https://github.com/OliverHellwig/sanskrit/blob/8aeed5a1343d0e48b64eb32af8c00e8c6eb29359/dcs/data/conllu/readme.md).

All661,511raw bytes and534accepted blocks remain bound to their sources.
The12comment/reconstruction differences, one refused block and one85byte
documentary-only source remain visible. No block was repaired, substituted or
joined across an exclusion. This inventory does not change E516's distinct
STRICT_LAYER_AGREEMENT view or any old model/prior/dictionary.

There are4,283integer analysis rows and2,743outer written FORM tokens.
Of the outer tokens,1,830are singletons and913cover multiple analyzed words,
covering2,453analysis rows. Thus token and analysis-word counts are not the
same denominator. The eight source folders have seven declared source groups,
including an empty source; six groups supply complete unflagged token pairs.
These groups are not certified independent authors or manuscript witnesses.

## Complete pair coverage, without hardening uncertain values

MISC entries retain exact spelling/order, raw strings, duplicate/malformed
states and all unknown fields. No Unicode normalization, percent decoding,
LEMMA substitution or missing-value inference occurs. Every analysis row has
an Unsandhied key;4,279values are exactly-one/nonempty and four are underscores.
The reconstruction key occurs on3,841analysis rows. Any presence is retained
as unknown reconstruction semantics, irrespective of its literal value.

An outer-token U pair is complete only when every covered child supplies one
usable U value. Parent/child reconstruction flags are retained too. Concatenated
child forms and concatenated U forms are explicitly derived strings; neither
is presented as original orthography or dictionary truth.

| Pair class | Written tokens | Equal to concatenated U | Different | Incomplete |
|---|---:|---:|---:|---:|
| Complete unflagged | 356 | 324 | 32 | 0 |
| Complete reconstruction-key present | 2,383 | 1,111 | 1,272 | 0 |
| Incomplete | 4 | 0 | 0 | 4 |

Of the913multiword tokens,225equal concatenated child FORM and688differ.
Their complete U comparisons have the same aggregate counts; individual
source pairs remain separately retained, without assuming the two comparisons
are interchangeable. Singletons have no component-joining difference by
definition;616complete singleton U comparisons differ from written FORM.

The complete summary and
pair-class equality supplement
retain every source and status. A mismatch alone cannot identify sandhi,
its direction or historical production. There is no data-dependent adequacy
threshold converting these counts into certified linguistic readiness.

## Correctness and research decision

Twenty correctness fixtures cover absent/duplicate/empty/bare MISC values,
literal Unicode and equals signs, reconstruction false-string conservatism,
parent flags, missing children, single/multiword grouping, refused/empty sources,
protected roles and immutability. The independent audit
does not import the new pair module. It replays all raw tab fields/MISC entries,
parent/child interval memberships, derived strings and complete summaries for
all4,283analysis rows and2,743outer tokens. Earlier negative parser predicates
are retained rather than all independently reimplemented again.

A later finite junction-local check would be a source-representation control:
can a specified transformation shape explain these pairs, and where does it
fail or become unconstrained? It would not establish a Sanskrit mechanism in
Voynich. The large flagged subset must not silently become a trusted training
corpus, and the32unflagged differences must not be selected as a favorable
standalone benchmark without retaining their complete comparison population.

Both guards closed with no physical disk events. No new source acquisition,
image, native/protected values, lookup field, normalization, language/key score,
prior/model fit, GPU/Azure, installation, reset, contact or publication occurred.
Historical external VAL exposure remains exactly E525; other27VAL/all39FINAL
and native protected exposure are unchanged. This source-readiness scope is CLOSED.
