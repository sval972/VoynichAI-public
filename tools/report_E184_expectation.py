from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E184/v1');assert load(O/'validation.json')['status']=='pass';report=Path('reports/E184_ANALYTICAL_ALLOCATION_MEAN_REPORT.md');assert not report.exists();results=load(O/'case_results.json');rows=[]
text='''# E184 — Analytical allocation means pass source-free exhaustive checks

2026-10-03. Qualification uses invented words only. Standard marginal expectations are not algorithm novelty and do not identify a Voynich mechanism.

## Question, fixed method and results

Can we calculate the average page count-cache loss over every allowed redistribution without drawing more manuscript shuffles? The page/length denominator remains fixed. Each word's count on a destination page has a hypergeometric marginal determined by the permitted stratum population, word count and page slots. We average the rising-factor negative log contribution against exact rational marginal weights, then sum these expectations. Linearity needs no independence between words; it does not provide a variance or tail probability.

The original five E181generated cases and all5,062unique allocations are preserved. Four additional fixed cases cover unequal page sizes, two development folds with swapped skewed bases, an extremely rare base probability, and a three-word-type vocabulary. Another450allocations give5,512total and18case/scope comparisons. No manuscript word or new source enters.

| Generated case | Scope | Allocations | Analytical mean total bits | Maximum mean difference |
|---|---|---:|---:|---:|
'''
for z in results:
 values=[z['allocations'],z['analytic']['total_nll_bits'],z['maximum_difference']];cells=[str(values[0]),f'{values[1]:.10f}',f'{values[2]:.12e}'];text+='| '+z['case']+' | '+z['scope']+' | '+' | '.join(cells)+' |\n';rows.append(dict(case=z['case'],scope=z['scope'],values=values,cells=cells))
text+='''
All18registered mean comparisons pass the unchanged1e-10tolerance. The maximum discrepancy is3.637978807091713e-12. Rare probabilities remain finite through stable log terms; immobile arrangements retain their exact expected score. These checks qualify this finite grid, not every possible larger input or a probability model fitted to meanings.

## Independent verification and scope

34scientific fixtures pass. The verifier does not import the production expectation/scoring implementation. It independently reconstructs all5,512allocations/scores and means, then enumerates success-position subsets for17distinct hypergeometric distributions, verifying144marginal contributions. Every marginal rational mass is1 and its mean count equals nK/N. All13,821priorsealed file checks pass. Complete generated data, allocation ledgers, contributions, failures/drafts and fixed means remain. Guards report no new storage events.

The calculation concerns an average. Correlations between word counts matter for the distribution around that average; summing marginal variances as if counts were independent is not authorized. This cannot replace E182's registered199draws or turn its.005resolution floor into an exact tail. It is not a new native confirmation and does not change the existing cache strength, witnesses, score weights, E180failures or held-out exposure.

## Plain-language explanation

**Question.** Instead of repeatedly rearranging words, can we calculate the average score across all possible permitted rearrangements?

**Approach.** We used invented texts short enough to rearrange exhaustively. We compared that exhaustive average with a formula that considers how often each word would land on each page.

**Findings.** The formula matched all18comparisons closely, including uneven page sizes, several word types and very rare words. It provides a checked way to calculate the average in these controls.

**Limits.** An average does not tell us how surprising one particular score is. This calculation has not read or translated any manuscript text, and larger manuscript-scale use still needs its own registered checks.

**Next step.** Separately register a TRAIN-only application to the frozen E182archives, with independent rational-weight reconstruction. Keep its interpretation as an effect-size calculation, preserve the earlier shuffle results, and avoid extra tuning or reserved-text exposure.

[Protocol](../experiments/E184_source_free_expectation_protocol_v1.md), [validation](../results/E184/v1/validation.json), [complete means and marginal terms](../results/E184/v1/case_results.json), [prior-art scope](LR004_WORD_DISTRIBUTION_REVIEW.md).
'''
report.write_text(text,encoding='utf-8');dump(O/'report_table_records.json',rows);print(dict(rows=18,numeric_cells=54))
