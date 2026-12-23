# How many lines must disagree under fixed sign replacements?

## Plain-language account

The preceding experiment converted about three quarters of unfamiliar words correctly. Could better replacements account for every remaining difference? We removed all spaces inside each retained line, allowed silent signs, and even let the conversion change from one physical leaf group to another. We then counted which letters occurred an odd number of times. Any fixed sign replacement must satisfy a set of arithmetic relationships between these counts, regardless of the order of the output letters.

At least **105 of 648** line tails in ZL and **326 of 1,460** in IT violate any such collection of local codes. The contradiction persists on lines where the readers wrote the same number of words. These figures give minimum counts. They do not single out the lines an editor misread. Differences in which physical span was retained, contextual ways of recording a mark and genuine disagreement about marks can all contribute.

The result establishes a limit on a widely useful way of converting between transcriptions. For comparisons involving the disputed word-position patterns, the next question is how much of the difference can be reproduced by changing only the recording system on the very same words.

## Certified lower bounds

| Reading | Retained selection | Lines | One code for all groups | Separate codes per group | Groups individually forcing errors | Lowest local fraction after one group omitted |
|---|---|---:|---:|---:|---:|---:|
| ZL | All | 648 | 170 | 105 (16.2%) | 13/43 | 14.9% |
| ZL | Equal word count | 490 | 104 | 55 (11.2%) | 10/43 | 9.6% |
| ZL | Unequal word count | 158 | 62 | 0 | 0/33 | 0% |
| IT | All | 1,460 | 457 | 326 (22.3%) | 24/45 | 21.3% |
| IT | Equal word count | 1,057 | 270 | 182 (17.2%) | 19/44 | 16.2% |
| IT | Unequal word count | 403 | 153 | 44 (10.9%) | 6/44 | 8.2% |

Both complete and equal-count samples pass the registered distributed-effect threshold in both readings. Neither unequal-count sample passes. Six IT groups supplied a positive local bound where eight were required. A zero bound in ZL leaves the true error rate open. Each selection has its own partition and proof. Adding or subtracting rows of this table cannot locate errors or estimate the benefit of changing codes between groups.

Each number counts retained lines, irrespective of how many characters would have to change. A nonzero lower bound also applies to arbitrary order-free output, internal spacing and a free fixed offset in the odd/even counts. The initially discarded word and the start of the retained span may differ between editors. The original f111r.14 restriction was applied before projection.

## Verification and scientific status

The [protocol](../experiments/E2289_READING_PARITY_BOUND.md) was frozen at `d1f915d89d75994c327223ebe39e3f64736694fa`. The auditor counted characters separately, transposed each winning packet and checked disjoint line identities plus both ranks. The shared summary has SHA256 `1c18b9f0e5082a6738755f0efd8df520558f51ab4ac7c075caf15a8525c6afd8`. Both four-file passes closed. Each took under three seconds.

This meets the internal standard for a reproducible mechanism constraint on these recorded training lines. The witnesses have shared editorial history. Novelty outside the project, physical causes, language and meanings remain unestablished.
