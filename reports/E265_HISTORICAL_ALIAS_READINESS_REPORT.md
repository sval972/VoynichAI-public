_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E265 — The fixed two-alias model is not ready for this historical control

2026-10-04. Independent scientific checks **PASS**. All three registered source-readiness predictions **FAIL**: no abbreviation family meets the frozen eligibility policy, so no pair or predictive sample is selected. No prediction model was fitted.

## Question and preserved source


All 63,226 original records remain accounted for. The original 59,158 accepted pairs contain 21,615 marked spans, 31 distinct sign strings, 210 sign/expansion pairs and 16 ambiguous signs. These totals were known from E013; they are not new discoveries. Exact Unicode, combining characters, private-use characters, case, source paths, positions and original decisions are preserved. No normalization or reparsing occurred.

## Frozen gate and outcome

Each family needed a single-codepoint sign with exactly one expansion of at least two codepoints, no marker inside that expansion, no alias in the expanded source, and every raw alias occurrence explained by the same marked sign. Minimum support was 100 spans, three page-event identifiers and ten carrier-word strings. Pairs additionally needed distinct, non-containing images and no proper suffix/prefix overlap, including self-overlap. Selection and the subsequent 1,000-record / 200-changed-record / five-page support gate were registered before counting.

There are **zero eligible families**, **zero qualifying pairs**, and **zero selected records**. The counts below overlap: one family may fail several rules. The policy deliberately retains the failures instead of adopting each sign's commonest expansion.

| Failed condition | Families |
|---|---:|
| ALIAS_PRESENT_IN_EXPANDED_SOURCE | 5 |
| FEWER_THAN_100_SPANS | 20 |
| FEWER_THAN_10_CARRIER_WORD_TYPES | 19 |
| FEWER_THAN_3_PAGE_EVENTS | 10 |
| MULTIPLE_EXPANSIONS | 16 |
| MULTI_CODEPOINT_SIGN | 12 |
| NOT_SHORTENING | 2 |
| UNMARKED_OR_COMPOSITE_SURFACE_OCCURRENCES | 8 |

The largest six families all have multiple expansions. Their exact distributions and every original record are retained in the machine-readable artifacts.

| Editorial sign codepoint | Marked spans | Carrier strings | Page events | Distinct expansions |
|---|---:|---:|---:|---:|
| U+0305 | 9246 | 2085 | 123 | 63 |
| U+035B | 4757 | 1016 | 123 | 4 |
| U+204A | 2786 | 1 | 121 | 2 |
| U+0365 | 1468 | 114 | 121 | 11 |
| U+036C | 876 | 369 | 119 | 4 |
| U+1DD3 | 829 | 136 | 120 | 7 |

This is a failure of the **specified deterministic framework with this source and these support rules**. It does not refute historical abbreviation, H003, or the edition's quality. Context-dependent expansion, composite marks and editorial variation are exactly the issues a richer model must represent rather than erase. Some single-expansion families also fail support requirements; ambiguity is not the sole failed condition.

## Correctness and operational record

All 24 scientific fixtures pass. Independent arithmetic reconstructs all 59,158 accepted raw/expanded pairs and all 21,615 spans, checks all 63,226 record decisions, all 31 family policies, marker distributions, pair/selection decisions and the empty output sample. Nine hundred exhaustive ordered image pairs over a two-symbol alphabet independently check overlap rules. Prior seals and original source hashes pass.

Primary execution took 4.63 seconds; independent verification took 41.67 seconds. Both storage guards report no physical events. No native text, protected split, GPU, Azure resource, publication or researcher contact was used. The primary's finite full-source run finished well below the stated time cap; interruption behavior was not separately tested.

## Decision and next research step

Do not relax E265 or force a deterministic expansion table onto the historical records. Develop a separate, registered probability model that retains multiple canonical readings and generates its own stopping point. First establish exact normalization and inverse-path arithmetic on transparent controlled examples without supplying true plaintext length. This would be a new abstract component model, not a historical mechanism or an exact likelihood for the earlier finite-deck cipher. A real historical predictive evaluation needs a later protocol with editorial uncertainty and source-level independence.

## Plain-language explanation

**Question.** Can our simple abbreviation model handle a manuscript whose editors tell us what abbreviated words stand for?

**Approach.** We checked every existing aligned record. A sign had to expand consistently and have enough examples; we kept all exceptions.

**Finding.** None of the sign families met all the requirements. The common signs often stood for more than one spelling, so our current one-sign/one-expansion assumption is too restrictive for this control.

**Limitations.** This does not tell us how Voynich works or disprove abbreviations. The source is an edited Old Norse manuscript, and some failures concern support or editorial representation.

**Next step.** Build a model that can consider several possible readings and lengths, then test its arithmetic on examples with known answers before applying it to historical or Voynich evidence.
