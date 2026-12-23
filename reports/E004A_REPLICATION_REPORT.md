# E004a historical-control reference replication

2026-09-19. Result: all 16 checked values passed; maximum absolute discrepancy among entropy values was 3.1e-14 bits, below the prospectively fixed 1e-10 tolerance. Integer counts matched exactly. Runtime was 0.063 seconds.

This independently implemented Python calculation reproduces the character-statistics columns for two cleaned Casebook exports in the [Lindemann–Bowern study repository](https://github.com/chirila/Voynich-public/tree/decc4caaa6515b86e42a219d1da8d81114736f2e). It does not reproduce the original transcription or cleaning process. The repository accompanies [Character Entropy in Modern and Historical Texts](https://arxiv.org/abs/2010.14697), already indexed as L006 in our source registry.

| Representation | Codepoints | Alphabet size | H1 | H2 | h2 = H2 − H1 |
| --- | ---: | ---: | ---: | ---: | ---: |
| Normalized | 15,195 | 41 | 4.4575532093 | 7.8750599836 | 3.4175067743 |
| Diplomatic | 14,646 | 54 | 4.5091676806 | 7.9443318143 | 3.4351641337 |

h0, H3 and h3 also matched. Spaces and combining Unicode codepoints are retained; there is no normalization, padding or circular boundary. The reference uses separately normalized n-gram samples and differences of their entropies. That finite-sample convention differs slightly from conditional entropy using the context marginal of the same bigram sample; both are explicitly implemented and tested. The latter diagnostic is 3.4176918252 and 3.4353509928 respectively.

The normalized-minus-diplomatic h2 difference is -0.0176573594 bits. This is descriptive for two correlated representations of this source. It is not a causal estimate of abbreviation, a matched Voynich comparison, or a rejection of shorthand. The Casebook texts include 1597 dates and therefore require chronological-context review before use as proxies for the manuscript's production setting. E002's within-token EVA entropy must not be directly compared with these document-level values.

## Provenance and limitations

Pinned upstream commit: `decc4caaa6515b86e42a219d1da8d81114736f2e`. Every selected file is verified against the repository Git blob and SHA-256. The two exported Casebook blobs equal their counterparts in the upstream R cleaned-data folder. Seven selected assets total 92,341 bytes; no additional Voynich transcription or large Wikipedia corpus was fetched. Upstream R scripts were inspected, not executed. No LICENSE/COPYING-named file was found in the pinned tree; public access and the paper's license do not establish repository-asset redistribution rights. Raw reference assets stay in the ignored local cache.

Our reader deliberately accepts only the inspected single-line UTF-8 structure and rejects quote/comment complications. This is a restricted equivalent input path for these files, not a general replacement for R scan. Five new tests cover hand-counted overlapping n-grams, explicit boundaries, relabeling, combining marks and the finite-sample estimator distinction; the complete suite has 25 passing tests.

Run `python tools/fetch_comparison_pilot.py` after `python tools/inventory_comparison_sources.py`, then `python tools/run_reference_replication.py --output results/E004a/reproduction` in a new empty directory. Protocol: `experiments/E004a_reference_replication_protocol.md`. Full targets/differences and hashes: `results/E004a/v1/results.json`. The current session resolved Python 3.13.15; the original foundation environment record remains preserved.

## Next decision

E004a establishes a reliable reference calculation, so proceed to a new E004b protocol with sample-size and boundary controls. Broaden historical sources with explicit dates, transcription conventions and rights; include constrained reversible encoders and nonsemantic generators with fixed budgets. Evaluate multiple observables, not entropy alone. No Voynich text, held-out partition, GPU or cloud resource was used in this stage.
