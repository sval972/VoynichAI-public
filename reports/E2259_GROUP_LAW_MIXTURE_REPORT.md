# E2259 | Mixing page profiles and productive edits leaves too few substitutions

## Plain-language account

The page-profile generator produced too many unfamiliar words and the productive editor too few. Could combining them explain the manuscript? We compared both on the same words and counted five features together, including both equal-length spelling substitutions and one-letter insertions/deletions. We first allowed one mixture for all groups, then let every physical group use its own best mixture, with access to the answers.

Neither mixture could match all five full-data averages in either transcription within the registered tolerances. Substitutions were the main obstacle. In ZL, even the best group-specific mixture missed by at least 1.71 times a prespecified tolerance, and the exclusion survived every omission. IT was much closer. Dropping one particular group made a common mixture feasible. Dropping either of two groups made a group-specific mixture feasible. The registered joint conclusion is open because the exclusion fails that robustness test in IT.

The page-profile rule predicted whole spellings better in 42 of 43 ZL groups and all 45 IT groups. Its average advantage was 0.874 and 0.824 bits per word. The fixed equal-prior mixture improved over the editing rule but lost a small amount against the profile rule in both transcriptions. The models differ in their fitting information, including documentary class annotations for the profile model. This forecast advantage does not establish a writer, language or translation.

## What limits the mixtures

| Per 1,000 within-record pairs | ZL observed / PAGE / EDIT | IT observed / PAGE / EDIT |
|---|---:|---:|
| One substitution | 19.66 / 10.16 / 9.79 | 17.85 / 11.63 / 10.33 |
| One insertion or deletion | 20.15 / 12.86 / 18.13 | 19.72 / 14.70 / 17.82 |
| Identical words | 9.28 / 8.66 / 9.82 | 9.84 / 9.38 / 10.15 |

These are means with equal weight for each physical group. The other primary measurements were unfamiliar words per word and identical pairs across adjacent records. The comparison used each model's mean over 19 stored trajectories. The five practical margins were 20, 2, 5, 5 and 2 per 1,000 opportunities for unfamiliarity, exact pairs, substitutions, indels and adjacent repeats respectively.

| Smallest maximum discrepancy, in units of the applicable margin | Full ZL | ZL across all checks | Full IT | IT across all checks |
|---|---:|---:|---:|---:|
| One mixture per transcription | 1.905 | 1.548–2.014 | 1.251 | 0.999–1.362 |
| One mixture per physical group | 1.710 | 1.362–1.860 | 1.125 | 0.879–1.258 |

A value above one places at least one measurement outside tolerance. In IT, omitting f2 made both mixtures attainable and omitting f27 made only the group-specific mixture attainable. Every single-cohort omission kept the full-data verdict. In the full IT group-specific comparison, the verified separating bound uses substitution alone. The full ZL bound combines predominantly substitution with unfamiliarity. Physical-group mixtures are a generous capacity calculation. Switching mechanisms word by word and other untested generators remain separate questions.

## Verification, limitations and next action

All 2,257 record identities and 17,676 held words reconciled across the parents. The audit independently counted neighbors, solved the dual optimization, and matched numerical bounds within 1.2e-15. A separate projection reconstructed every feasible weight's deviation and separating bound from the saved counts. All 1,677 file admissions per phase were consumed, including 1,672 synthetic profile files. Parent archive and simulation identities, admissions, seeds, group-level witnesses and original results remain available locally. Freeze a1ac16db580d43bff1d29e441f26f6e8a121d1a5, producer SHA256 4c0de0785287a9f51f83990989e733ab3584f81504557ff0a05386b80599587f. Producer and audit required 34.8 and 12.3 seconds. No protected source was used. Finite simulation, selected model pair, repeated TRAIN use, fitted historical profiles and correlated transcriptions limit the conclusions. No certified intermediate breakthrough.

Next test whether the substitution shortage comes from the spellings present on a generated page or from how that page distributes those same words among its lines. The two explanations make different predictions when every page keeps its entire word inventory and line shapes. The present study cannot separate them.
