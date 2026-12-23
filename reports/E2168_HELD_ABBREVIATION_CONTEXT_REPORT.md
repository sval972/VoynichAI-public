# E2168. Immediate context gives no supported gain over the abbreviation prior

## In plain language

A readable medieval edition sometimes expands the
same exact written abbreviation in two different ways.
We gave all forecasts those candidate expansions and
the same geometry for unchanged neighboring words.
One forecast used how often the editors give each
expansion. The others also used two signs from each
available neighbor. One context model learned from the
same written form, while the other learned only from
different written forms of the same expanded word.

On 553 words from held page events, the same-form
context made predictions worse under the registered
rule. The cross-form context did better than that
version. Its comparison against word frequencies
remained uncertain, and it chose the correct expansion
the same number of times as the frequency baseline.
The fewer common expansions gave no clear advantage
in the separate comparison.

This measures known editorial choices in this edition.
The immediate sign context tested here has no established
gain over its frequency reference. We will next test an
observable manuscript question on its own terms. Does an
earlier context help choose which recorded spelling
recurs, apart from the most recent word of its shape?

## Frozen held evidence

**OPEN_OR_MIXED**. There are 21,275 marked changed words;
4,302 lack an unchanged immediate neighbor, and 16,420
more lack the required fitting ambiguity. We score 553
words in 112 page events at 10 exact written forms.
Nine true expansions fall outside the fitting candidate
sets and enter the explicit OTHER outcome. Both sides
are available for 227 scored records. Across folds, the
number of eligible exact written forms is
9, 9, 8, 9, 9. The main and nonmodal gates
pass. Fitting and assessment use disjoint original page
events in each rotation.

Effects are ordered forecast differences in bits per
word, equal-page weighting, 2,000 paired ranges, a .02
margin and all page deletions. Hits order is baseline,
same-form context, cross-form context.

| Scope | Targets / pages / forms | Top-choice hits | Same − base | Cross-form − base | Cross-form − same |
| --- | ---: | ---: | --- | --- | --- |
| ALL | 553 / 112 / 10 | 379 / 360 / 379 | -0.09161 [-0.19412, -0.00018] NEGATIVE | 0.00652 [-0.01138, 0.02460] OPEN | 0.09813 [0.00478, 0.20405] POSITIVE |
| NONMODAL | 163 / 63 / 6 | 0 / 20 / 7 | -0.09656 [-0.30683, 0.10973] OPEN | 0.02961 [-0.01477, 0.07135] OPEN | 0.12616 [-0.07184, 0.34463] OPEN |

The main cross-form versus same-form difference is
+.09813 bits. Transfer's gain of +.00652 over the
word reference stays open. The same-form negative
main result has the upper group range near zero;
all deletions clear the negative margin. In the
nonmodal subset the baseline has zero top-choice
hits by definition. The 20 and seven context hits
come with unresolved proper-score differences.
These selected forms, documented editorial labels,
and attached lines cannot establish the strength
of context for other abbreviations or for Voynich.

## Verification and closure

Freeze `ab51edd35b3fc34c75b46ee6795695ec49ccf976`. Producer
SHA256 `32f8f2331cd0817d44dcf50280024498821830ec877b44af4d84e05bf67e4792`.
Maximum audit delta 3.5527e-15.
Complete original 59,158 accepted and 4,068 excluded
records reconcile. Independent codepoint extraction,
rational normalization, and page ledger checks agree.
Producer 3.584 s and auditor 4.170 s, both below
257 MiB. Decoded output 314,736 bytes.
Both exact E013 scopes are consumed and closed. No
Voynich, protected, raw, outside or image passes.

[Protocol](../experiments/E2168_HELD_ABBREVIATION_CONTEXT_PROTOCOL.md) |
Closure
