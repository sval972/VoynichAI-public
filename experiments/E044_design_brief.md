# E044 design — Competing terminal correspondence support and ambiguity

Question: do training transcriptions contain adequate same-folio contrasting examples for six fixed literal tail relations, without selecting a single counterpart as correct? This is support/readiness for future image work, not an allography test, decoder or another predictive-model expansion.

Fixed candidate relations from E043: r/m, l/m, iin/m, iin/im, iiin/im, y/g. The first is the existing project candidate; four same-length r/l paths and multi-i replacements motivate generator alternatives; the linguistic review motivates iin/m and y/g. Preserve their different historical status. Do not add/drop families after seeing counts.

Before running, inspect E030/E031 saved-data APIs and freeze exact eligibility on already training-only matched passages. Use unchanged source spellings, line positions and physical-folio groups. Specify literal-tail segmentation, nonempty base, exact counterpart construction and standalone-unit boundary sensitivity. Multi-character tails are not phonetic units. Preserve overlapping matches and multiple possible counterparts per endpoint token; never normalize or merge witness strings.

Report all candidates, shared bases, same-folio counterpart support and concentration, explicit failure categories and witness disagreement. A case-preparation gate must be justified and fixed before outcomes, separate from E031's existing inference gate. Its purpose is to decide which families can supply a small source-image contrast set, not to rank their truth. Do not compute new model scores, reference tails, language likelihoods or main-holdout summaries.

If support exists, freeze a small balanced selection for a subsequent image audit, including ambiguous endpoints and failures. Do not visually inspect new cases during the readiness experiment. Exact pair/source-record reconstruction and tests for overlapping tails, empty base, boundary preservation and group restrictions required. All new reports need plain-language explanation. No GPU/Azure expected.
