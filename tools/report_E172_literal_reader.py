from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E172/v1');s=load(O/'summary.json');v=load(O/'validation.json');assert v['status']=='pass' and s['full_budget_completed'];M=load(O/'metrics.json');A=load(O/'macro_metrics.json');S=load(O/'subset_metrics.json');groups=('fit01','fit02','fit03','fit04');arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine');p=Path('reports/E172_LITERAL_READER_REPORT.md');assert not p.exists()
def metric(a,mode,g):return next(z for z in M if (z['arm'],z['mode'],z['role'])==(a,mode,g))
def macro(a):return next(z['source_macro_CER'] for z in A if (z['arm'],z['mode'])==(a,'beam32'))
def table(h,rows):return '| '+' | '.join(h)+' |\n|'+'---|'*len(h)+'\n'+'\n'.join('| '+' | '.join(z)+' |' for z in rows)
practice=[[a]+[f"{100*metric(a,'beam32',g)['CER']:.4f}%" for g in groups]+[f'{100*macro(a):.4f}%',str(sum(metric(a,'beam32',g)['exact_lines'] for g in groups))] for a in arms];background=[];subsets=[]
for a in arms:
 for mode in ('greedy','beam32'):
  old=metric(a,mode,'reused_letter_free_background');new=metric(a,mode,'prospective_Gaussian_background');background.append([a,mode,str(old['nonempty_outputs']),str(old['decoded_codepoints']),str(new['nonempty_outputs']),str(new['decoded_codepoints'])])
 for subset in ('original92','added'):
  selected=[z for z in S if z['arm']==a and z['mode']=='beam32' and z['subset']==subset];n=sum(z['target_codepoints'] for z in selected);e=sum(z['edit_errors'] for z in selected);subsets.append([a,subset,str(sum(z['lines'] for z in selected)),str(n),str(e),f'{100*e/n:.4f}%' if n else 'undefined',str(sum(z['exact_lines'] for z in selected))])
status=lambda k:'PASS' if s[k] else 'FAIL'
text=f"""# E172: Known-script reader with a literal punctuation-preserving practice corpus

## Fixed question and corpus

Can a separately fitted literal32class reader meet practice and generated-background readiness across all four existing FIT groups? The [protocol](../experiments/E172_literal_reader_protocol_v1.md), [registration](../data/metadata/E172_preregistration.json) and [exposure](../data/metadata/E172_exposure.json) freeze the experiment before source features or updates. E170's documentary view and E171's exact numerical controls precede fitting.

All {s['total_ready_rows']} qualified whole lines enter, including the exact original92 and {s['new_ready_rows']} additions. The literal alphabet appends apostrophe/colon to the old30class order; no old weights are reinterpreted. No mark is stripped, normalized or expanded. Original source boxes, supplied masks, gray32px views, aspect, RTL direction, two-pixel time steps and five contexts are retained. Coarse uses41inputs/64hidden/4,704parameters; fine81inputs/41hidden/4,665parameters. Both correctly paired and mispaired arms are included without choosing a winner from E169.

A wrong donor is the first subsequent cyclic row in the same source with a different literal target and a feasible target at the recipient time length. Every row has a donor; none is omitted or replaced. Shared fresh seed172003 within architecture, equal-source8draws per round, fixed600rounds, fixedemptyweight4 and clipped Adam give153,600totalupdates/38,400perarm, with4,800real draws per source. No best checkpoint or background-selected threshold is chosen.

## Full practice endpoint, beam32

{table(['Model','FIT01 CER','FIT02 CER','FIT03 CER','FIT04 CER','Equal-source CER','Exact lines'],practice)}

CER counts edits per reference character and can exceed100%. Equal-source CER averages the four source rates. These are practice scores. Wrong-target models test correspondence under the frozen assignment, not universal chance accuracy. Distinct documentary groups do not certify independent scribes.

## Original and added practice subsets

{table(['Model','Subset','Lines','Reference characters','Edits','Pooled CER','Exact lines'],subsets)}

Subset CER here pools reference characters; it differs from the equal-source primary summary. Both subsets are exposed training material, not independent evaluation. Enlarged alphabet, membership, initialization and optimization exposure jointly differ from earlier models; these comparisons cannot isolate a causal punctuation benefit.

## Generated-background refusal

{table(['Model','Decoder','Reused false /64','Reused insertions','New-noise false /16','New-noise insertions'],background)}

All80constructions remain. Four prospective whites duplicate old rasters;12nonwhite cases use the fixed new seed172000+10000*T+A. These are synthetic writing-free controls rather than a natural-paper failure population. Empty-reference CER is undefined; false-output and insertion counts are retained.

## Registered predictions and verification

- Paired correspondence in each source, both architectures: **{status('primary_practice_prediction_pass')}**.
- Every paired source beamCER<=50%, both architectures: **{status('source_fit_prediction_pass')}**.
- Both paired architectures/decoders empty on every background: **{status('background_refusal_prediction_pass')}**.
- Joint engineering readiness: **{status('primary_engineering_prediction_pass')}**.

Allfixed work completed. {v['fixture_tests']} scientific fixtures pass. Independent verification reconstructs194literal qualifications, {v['scalar_source_features_verified']} scalar source feature blocks, all600sampling rounds/153,600updates, {v['checkpoints_verified']} fulloptimizer checkpoints, {v['outputs_verified']} outputs,48primary/64subsetmetrics, {v['independent_graph_probabilities']} exactgraph probabilities and {v['pruned_prefix_bounds']} beam bounds. All {v['prior_unique_hash_checks']} prior sealed paths pass. [Validation](../results/E172/v1/validation.json), [summary](../results/E172/v1/summary.json), [metrics](../results/E172/v1/metrics.json), [subsets](../results/E172/v1/subset_metrics.json) and [endpoint](../results/E172/v1/final_model_freeze.json) preserve the result.

Physical glyph fidelity, contour ownership, atypical-final/allograph policy, independent scribes and mixed image-rights gates remain open. CAL is never fitted or used as pristine confirmation; E166's failed evaluation remains unchanged. No FINAL, unselected, author-test or native content is inspected. No GPU, Azure, publication or contact is used. Storage monitoring accompanies long workers and preserves interrupted output on any new errors.

## Next step

A separate frozen diagnostic can explain the finer-reader practice/refusal tradeoff without changing weights or selecting a threshold. Genuinely unseen-source reading still requires a distinct frozen data/evaluation contract and documented source policies. No practice success authorizes a Voynich translation.

## Plain-language explanation

We trained new readers on {s['total_ready_rows']} known-script practice lines, keeping documented colon and apostrophe marks instead of dropping them. We tested both ordinary and finer image detail, with the same fixed training budget, and included deliberately mismatched-answer readers as controls.

The correctly paired coarse reader needs about {100*macro('paired_coarse'):.1f} character corrections per100reference characters; the finer reader needs about {100*macro('paired_fine'):.1f}, weighting manuscripts equally. The practice readiness check {('passed' if s['source_fit_prediction_pass'] else 'failed')}, and the strict no-invented-text check {('passed' if s['background_refusal_prediction_pass'] else 'failed')}. Every model and failed case remains in the tables.

Adding practice data also changes the task, so we cannot attribute a difference from earlier readers only to punctuation. We have checked numerical correctness and fixed training results; we have not proved that every label matches a physical glyph or that the reader works on a new manuscript. No Voynich language or translation has been established.
"""
p.write_text(text,encoding='utf-8');dump(O/'report_tables.json',dict(practice_rows=practice,background_rows=background,subset_rows=subsets));print(dict(report=p.as_posix(),joint=status('primary_engineering_prediction_pass')))
