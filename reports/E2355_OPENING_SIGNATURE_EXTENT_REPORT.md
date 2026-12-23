# The first sign identifies openings on other folios

## Plain-language account

We took three consecutive nonterminal lines immediately after a recorded end mark and asked which of the first two was the opening line. A model learned typical signs from other physical folios. Looking only at the first written sign gave 99.2% accuracy in ZL and 93.1% in IT, averaging each folio equally. It ranked all 33 strictly agreeing cases correctly. That common sample fell short of the registered 40-case minimum.

The last sign of the opening word and the edges of the next word gave much weaker predictions. Neither projection passed the three-panel rule. These data locate a strong clue at the first sign. They cannot distinguish a prefixed ornament from a different first word, and give no external evidence about what the sign means.

| Reading | Windows / folios | Opening vs second, first sign | Second vs third, same trained rule | First word's last sign, opening accuracy | Next word's edges, opening accuracy |
|---|---:|---:|---:|---:|---:|
| ZL | 48 / 16 | 99.2% | 18.1% | 60.2% | 56.1% |
| IT | 100 / 25 | 93.1% | 19.4% | 50.8% | 46.8% |
| Both readings agree on all six words | 33 / 15 | 100.0% | 15.6% | 50.0% | 63.1% |

The very low second-versus-third score means that the third line more often looked like an opening than the second. Whether this reflects a recurring alternation or a distinctive second line was outside the original decision. Test these against one another on longer stretches, with page-line parity and stretch length controlled. The held-folio models and uncertainty intervals describe reused TRAIN. Persistent first-sign evidence in both individual sources does not meet the registered common-panel standard or establish a decipherment breakthrough.

Cycle 55 review. E2352/53 delimited what an externally supplied title catalogue and one-to-one rule can recover in known entries, including six confident wrong assignments. E2354 ruled out majority written opener repetition in IT alone. E2355 locates predictive opening information but also identifies a confound in treating all subsequent lines as exchangeable. Park the title and verbatim-repeat packages. Prioritize the latter manuscript uncertainty over fitting a decorative prefix to the opening word before its baseline is understood. A new physical opening-glyph panel still lacks independently qualified cases (E1568/E2301), so no image exception is sought.

Two full assay passes agreed, including separate counting and likelihood ranking. [Frozen protocol](../experiments/E2355_OPENING_SIGNATURE_EXTENT.md), [full uncertainty and omissions](../results/E2355/auditor_summary.json), selection losses. Freeze `b8fc51fb09`, result digest `08ef254a7afe886401139b942f0e8b018526c1cd7a8790e21f6dcb77fc9b7e8d`. Source passes closed.
