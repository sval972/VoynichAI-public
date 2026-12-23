from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E177/v1');s=load(O/'summary.json');v=load('results/E177/v2/validation.json');assert v['status']=='pass' and s['full_budget_completed'];M=load(O/'metrics.json');A=load(O/'macro_metrics.json');S=load(O/'subset_metrics.json');groups=('fit01','fit02','fit03','fit04');arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine');p=Path('reports/E177_RECURRENT_FIT_REPORT.md');assert not p.exists()
def metric(a,mode,g):return next(z for z in M if (z['arm'],z['mode'],z['role'])==(a,mode,g))
def macro(a):return next(z['source_macro_CER'] for z in A if (z['arm'],z['mode'])==(a,'beam32'))
def table(h,rows):return '| '+' | '.join(h)+' |\n|'+'---|'*len(h)+'\n'+'\n'.join('| '+' | '.join(z)+' |' for z in rows)
practice=[[a]+[f"{100*metric(a,'beam32',g)['CER']:.4f}%" for g in groups]+[f'{100*macro(a):.4f}%',str(sum(metric(a,'beam32',g)['exact_lines'] for g in groups))] for a in arms];background=[];subsets=[]
for a in arms:
 for mode in ('greedy','beam32'):
  old=metric(a,mode,'reused_letter_free_background');reused=metric(a,mode,'reused_E172_Gaussian_background');new=metric(a,mode,'prospective_Gaussian_background');background.append([a,mode,str(old['nonempty_outputs']),str(old['decoded_codepoints']),str(reused['nonempty_outputs']),str(reused['decoded_codepoints']),str(new['nonempty_outputs']),str(new['decoded_codepoints'])])
 for subset in ('original92','added'):
  selected=[z for z in S if z['arm']==a and z['mode']=='beam32' and z['subset']==subset];n=sum(z['target_codepoints'] for z in selected);e=sum(z['edit_errors'] for z in selected);subsets.append([a,subset,str(sum(z['lines'] for z in selected)),str(n),str(e),f'{100*e/n:.4f}%' if n else 'undefined',str(sum(z['exact_lines'] for z in selected))])
status=lambda k:'PASS' if s[k] else 'FAIL'
historical=load('results/E172/v1/macro_metrics.json');comparison=[[kind,f"{100*next(z['source_macro_CER'] for z in historical if z['arm']=='paired_'+kind and z['mode']=='beam32'):.4f}%",f"{100*macro('paired_'+kind):.4f}%"] for kind in ('coarse','fine')]
text=f"""# E177: Negative recurrent practice result with preserved numerical failure

The original E177 numerical gate remains FAIL; its original validation is absent. The separate version2 audit verifies fixed endpoint outputs and metrics, not a full original experiment PASS.

## Fixed question and corpus

Can a separately fitted literal32class reader meet practice and generated-background readiness across all four existing FIT groups? The [protocol](../experiments/E177_recurrent_FIT_protocol_v1.md), [registration](../data/metadata/E177_preregistration.json) and [exposure](../data/metadata/E177_exposure.json) freeze the experiment before any new updates. E176's source-free recurrent numerical qualification and the architecture/implementation dated before E174CALexposure precede fitting. No CAL result supplies an architecture, feature, label, threshold or model winner.

All {s['total_ready_rows']} qualified whole lines enter, including the exact original92 and {s['new_ready_rows']} additions. The literal alphabet appends apostrophe/colon to the old30class order; no old weights are reinterpreted. No mark is stripped, normalized or expanded. Original source boxes, supplied masks, gray32px views, aspect, RTL direction, two-pixel time steps and five contexts are retained. Coarse uses41inputs/24hidden per direction/4,688parameters; fine81inputs/18hidden per direction/4,748parameters. Ordinary bidirectional tanh recurrence uses zero boundary states and full line context, with no extra trainable bias beyond the existing constant feature. This is established architecture, not algorithm novelty. Both correctly paired and mispaired arms are included without choosing a winner from E169.

A wrong donor is the first subsequent cyclic row in the same source with a different literal target and a feasible target at the recipient time length. Every row has a donor; none is omitted or replaced. Fresh initialization seed177003 shared within architecture, unchanged sampler seed172003, equal-source8draws per round, fixed600rounds, fixedemptyweight4 and clipped Adam give153,600totalupdates/38,400perarm, with4,800real draws per source. No best checkpoint or background-selected threshold is chosen.

## Full practice endpoint, beam32

{table(['Model','FIT01 CER','FIT02 CER','FIT03 CER','FIT04 CER','Equal-source CER','Exact lines'],practice)}

CER counts edits per reference character and can exceed100%. Equal-source CER averages the four source rates. These are practice scores. Wrong-target models test correspondence under the frozen assignment, not universal chance accuracy. Distinct documentary groups do not certify independent scribes.

## Historical matched-budget reference

{table(['Representation','E172 local equal-source CER','E177 recurrent equal-source CER'],comparison)}

Both datasets and update counts match; initial random weights and model architecture differ. No outcome-selected winner is declared.

## Interpretation of the fixed endpoint

A larger context field does not by itself establish better reading. The recurrent paired coarse aggregate is worse than its mispaired control, and both paired recurrent aggregates are worse than the historical local readers. Every registered readiness/comparator prediction fails at this endpoint. This is a negative result for these particular architecture/initialization/optimizer/budget combinations, not evidence that recurrent context is useless or that the export is unreadable. No learning rate, checkpoint or blank threshold is selected after the result. A separately registered source-free learnability control can distinguish basic optimization readiness from physical-source uncertainty.

## Original and added practice subsets

{table(['Model','Subset','Lines','Reference characters','Edits','Pooled CER','Exact lines'],subsets)}

Subset CER here pools reference characters; it differs from the equal-source primary summary. Both subsets are exposed training material, not independent evaluation. The data, label policy, sampler, donors, empty recipes and update budget match E172 exactly; recurrent architecture and initialization jointly differ. The approximately equal parameter counts do not isolate a pure context or resolution effect.

## Generated-background refusal

{table(['Model','Decoder','Old constructions nonempty /64','Old insertions','Reused E172 noise nonempty /16','Reused insertions','New E177 noise nonempty /16','New insertions'],background)}

All80earlierconstructions remain, plus16fixed E177Gaussian cases. Four new whites duplicate earlier rasters;12newnonwhite cases use the fixed seed177000+10000*T+A. These are synthetic writing-free controls rather than a natural-paper failure population. Empty-reference CER is undefined; false-output and insertion counts are retained.

## Registered predictions and verification

- Paired correspondence in each source, both architectures: **{status('primary_practice_prediction_pass')}**.
- Every paired source beamCER<=50%, both architectures: **{status('source_fit_prediction_pass')}**.
- Both paired architectures/decoders empty on every background: **{status('background_refusal_prediction_pass')}**.
- Joint engineering readiness: **{status('primary_engineering_prediction_pass')}**.
- Both paired recurrent equal-source beamCER below their historical E172 counterparts: **{status('historical_comparator_prediction_pass')}**.

The original independent audit reached194literal qualifications,352scalar source features,600sampling rounds/153,600updates and31fulloptimizer checkpoints, then failed its original1e-10scalar/matrix predicate. The complete original failed code/log remains. E183 separately reconstructed all1,088emission/hidden matrices bit-exactly, finding5gate failures in mismatched controls and no frame/greedy changes. The original gate is not changed or retroactively passed.

The version2 endpoint audit reuses E183verified matrices and checks {v['fixture_tests']}fixtures, {v['outputs_verified']}fixed outputs,56primary/64subsetmetrics, {v['independent_graph_probabilities']}independent exactgraph probabilities and {v['pruned_prefix_bounds']}beam lowerbounds. It does not rerun raw-source qualification or training. {v['prior_unique_hash_checks']}priorsealed paths pass. [Scoped output audit](../results/E177/v2/validation.json), [original failure](../results/E177/v1/verification_failure_v1.json), [precision report](E183_RECURRENT_PRECISION_REPORT.md), [summary](../results/E177/v1/summary.json), [metrics](../results/E177/v1/metrics.json), [subsets](../results/E177/v1/subset_metrics.json) and [endpoint](../results/E177/v1/final_model_freeze.json) preserve the result. Beam replay uses the same previously qualified export recursion; selected/reference sequence probabilities are independently calculated. Finite-width pruning does not certify globally most likely transcripts.


Physical glyph fidelity, contour ownership, atypical-final/allograph policy, independent scribes and mixed image-rights gates remain open. CAL is never fitted or used as pristine confirmation; E166's original qualification failure and E174's later failed fixed reading readiness both remain unchanged. No FINAL, unselected, author-test or native content is inspected. No GPU, Azure, publication or contact is used. Storage monitoring accompanies long workers and preserves interrupted output on any new errors.

## Next step

Preserve this fixed comparison without selecting a winner or tuning it on CAL. The separate source-free page-confounding benchmark tests statistical attribution, not these readers. Before additional image-model tuning, examine independent learning controls and physical label/natural-background fidelity. No practice score authorizes a Voynich translation.

## Plain-language explanation

We trained readers that can use context across a whole image line in both directions. They received exactly the same {s['total_ready_rows']} practice lines and number of learning updates as the earlier local readers. We kept both image representations and deliberately wrong-answer controls.

The correctly paired coarse reader needs about {100*macro('paired_coarse'):.1f} character corrections per100reference characters; the finer reader needs about {100*macro('paired_fine'):.1f}, weighting manuscripts equally. All registered predictions fail at this fixed endpoint, including the comparison with the earlier readers. The practice readiness check {('passed' if s['source_fit_prediction_pass'] else 'failed')}, and the strict no-invented-text check {('passed' if s['background_refusal_prediction_pass'] else 'failed')}. Every model and failed case remains in the tables.

The historical local-reader comparison changes architecture and initial random weights together, so one result cannot prove why a difference occurred. No extra practice line, new label or calibration example was added. We have separately checked fixed output records, but the original numerical gate remains failed; we have not proved that every label matches a physical glyph or that the reader works on a new manuscript. No Voynich language or translation has been established.
"""
p.write_text(text,encoding='utf-8');dump(Path('results/E177/v2')/'report_tables.json',dict(practice_rows=practice,background_rows=background,subset_rows=subsets,comparison_rows=comparison));print(dict(report=p.as_posix(),joint=status('primary_engineering_prediction_pass')))
