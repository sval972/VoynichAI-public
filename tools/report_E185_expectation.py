from pathlib import Path
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E185/v1');v=load(O/'validation.json');assert v['status']=='pass';p=Path('reports/E185_TRAIN_ANALYTICAL_ALLOCATION_REPORT.md');assert not p.exists();s=load(O/'summary.json')
t='''# E185 — Fixed TRAIN analytical allocation means

2026-10-03. Adaptive effect-size accounting; no independent confirmation or translation.

## Question and method

E182 found word concentration on pages under two named redistribution controls. E185 asks how far the observed complete count-cache score falls below the exact null average. It uses the six frozen E180 TRAIN archives and preserves every E182 draw, tail, literal token, page, physical leaf, development fold, baseline and alpha20. The first scope reallocates words within physical leaf and length; the second within development fold and length. Page slots and word populations are fixed. Exact rational hypergeometric marginal weights give the expected contribution of each word to each page; summing expectations requires no independence between counts.

## Results

Positive mean-minus-observed values show lower observed cache loss than the null average. Bits measure this particular predictive score; they are not translated information or a measure of decipherment progress.

| View | Scope | Observed bits | Analytical mean bits | Mean minus observed bits | Difference per character | Analytical minus 199-draw mean bits | Original tail |
|---|---|---:|---:|---:|---:|---:|---:|
'''
for view,z in s['views'].items():
 for scope,a in z['scopes'].items():
  cells=[f"{x:.9f}" for x in [a['observed_total_nll_bits'],a['expected']['total_nll_bits'],a['analytical_mean_minus_observed_bits'],a['analytical_mean_minus_observed_bits_per_character'],a['analytical_minus_MonteCarlo_mean_bits'],a['unchanged_E182_conditional_tail']]]
  t+='| '+view+' | '+scope+' | '+' | '.join(cells)+' |\n'
t+='''
The adaptive registered sign prediction holds in all six views under both scopes. Six views contain four distinct fingerprints. Three IT representations have bit-identical ordered canonical slots and reuse one deterministic calculation; their separate records are preserved, and they are not independent replications. The within-leaf result is more specific than a difference between leaves alone, but it does not distinguish subject matter, writing procedure, page layout or transcription effects. These averages do not rescue E180's failed global-LEX comparisons or weak pooled gains.

## Verification and limits

40 scientific fixtures passed. The independent verifier rebuilt all six ordered TRAIN slot archives, checked all 395,956 unique marginal contributions (658,964 view contributions), and reconstructed 24,270 exact rational marginal distributions using consecutive weight ratios rather than production combination enumeration. Every distribution has mass1 and expected count nK/N. It checked page, leaf, pooled and complete means, original observed scores, original Monte Carlo comparisons and aliases. Maximum independent discrepancy was 4.547473508864641e-13 against the frozen 1e-10 tolerance. All 13,903 prior sealed file checks passed. Both guarded workers completed with no new storage events; calculation took about24 seconds and verification about39 seconds.

This is an adaptive follow-up to E182, not a fresh significance test. A marginal mean gives no exact tail, variance or quantile. All original E182 conditional tails remain .005, the resolution floor of its unchanged199 draws. No new shuffles, strength tuning, language selection, global corpus parsing or validation/test/CAL/FINAL exposure occurred. Finite-precision logarithms remain numerical approximations although marginal weights are exact rational numbers. Structural fit does not identify language, cipher or meaning.

## Plain-language explanation

**Question.** Are the words on a page arranged in a way that makes that page easier to predict than an ordinary allowed rearrangement?

**Approach.** We used the existing training texts and calculated the average score over all permitted rearrangements, rather than creating more random rearrangements. We kept the earlier rules and independently checked the arithmetic.

**Findings.** Every tested text version has a better observed score than the calculated rearrangement average. Words cluster by page even when the comparison stays within a physical leaf. This sharpens the size of a pattern already found in E182.

**Limits.** Clustering does not tell us what a word means. A recipe, a writing habit, a copying process or a layout rule can all create clusters. This follow-up does not supply a stronger probability claim or a decipherment.

**Next step.** Use controls that distinguish plausible mechanisms, with explicit predictions. In parallel, test the image reader on invented symbols with known answers to learn whether its optimization can work before relying on historical labels or manuscript pictures.

[Protocol](../experiments/E185_TRAIN_expectation_protocol_v1.md), [independent validation](../results/E185/v1/validation.json), [complete results](../results/E185/v1/summary.json), [E182 report](E182_TRAIN_PAGE_ALLOCATION_REPORT.md), [prior-art review](LR004_WORD_DISTRIBUTION_REVIEW.md).
'''
p.write_text(t,encoding='utf-8');lines=[x.split('|')[1:-1] for x in p.read_text(encoding='utf-8').splitlines() if x.startswith('| ') and not x.startswith('| View')];assert len(lines)==12
for line,(view,scope,a) in zip(lines,[(view,scope,a) for view,z in s['views'].items() for scope,a in z['scopes'].items()]):
 vals=[a['observed_total_nll_bits'],a['expected']['total_nll_bits'],a['analytical_mean_minus_observed_bits'],a['analytical_mean_minus_observed_bits_per_character'],a['analytical_minus_MonteCarlo_mean_bits'],a['unchanged_E182_conditional_tail']];assert [x.strip() for x in line]==[view,scope]+[f'{x:.9f}' for x in vals]
for link in re.findall(r'\]\(([^)]+)\)',t):
 if '://' not in link:assert (p.parent/link).exists(),link
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_and_table_audit_sha256=sha(__file__),rows_verified=12,numeric_cells_verified=72,independent_scientific_verifier='tools/verify_E185_TRAIN_expectation.py'));print(dict(report=p.as_posix(),rows=12,cells=72))
