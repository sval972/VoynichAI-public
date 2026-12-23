from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E174/v1');s=load(O/'summary.json');v=load(O/'validation.json');assert v['status']=='pass';sources=load(O/'source_summaries.json');M=load(O/'metrics.json');p=Path('reports/E174_LITERAL_CAL_REPORT.md');assert not p.exists();gate=s['qualification_gate_pass'];full=s['accuracy_evaluated']
def table(h,rows):return '| '+' | '.join(h)+' |\n|'+'---|'*len(h)+'\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in rows)
qrows=[[z['source'],z['lines'],z['original_ready'],z['literal32_eligible'],z['ready_rows'],z['ready_reference_characters']] for z in sources]
def metric(a,m,g):return next(z for z in M if (z['arm'],z['mode'],z['role'])==(a,m,g))
rows=[]
for a in ('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine'):
 rows.append([a]+[f"{100*metric(a,'beam32',g)['CER']:.4f}%" if full else 'not evaluated' for g in ('cal01','cal02')]+[sum(metric(a,'beam32',g)['exact_lines'] for g in ('cal01','cal02')) if full else 'not evaluated'])
qualstatus='PASS' if gate else 'FAIL'
def status(k):return ('PASS' if s[k] else 'FAIL') if full else 'NOT EVALUATED'
white=[[a,m,sum(metric(a,m,'matched_white:'+g)['nonempty_outputs'] for g in ('cal01','cal02')) if full else 'not evaluated',sum(metric(a,m,'matched_white:'+g)['decoded_codepoints'] for g in ('cal01','cal02')) if full else 'not evaluated'] for a in ('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine') for m in ('greedy','beam32')]
text=f'''# E174: The unchanged literal32 reader contract on previously qualified CAL sources

## Frozen question and exposure

Can both already qualified CAL sources provide at least five whole lines under the literal policy defined from FIT, and, conditionally, do the fixed readers transport? All four E172 endpoints, labels, policy, frontend, source identities, geometry and decoders were fixed before this new qualification. [Protocol](../experiments/E174_literal_CAL_protocol_v1.md), [registration](../data/metadata/E174_preregistration.json), [exposure](../data/metadata/E174_exposure.json).

This is an adaptive follow-up to the preserved [E166 failed qualification](E166_CAL_QUALIFICATION_FAILURE_REPORT.md). CAL text/pixels were exposed then for qualification; they are not pristine confirmation. No CAL label/sign selected the literal alphabet, features, architecture, training settings or a winning model. The prospective recurrent design is separately dated in [pre-CAL version2](../data/metadata/FIT_recurrent_design_context_before_E174_v2.json). No training, source substitution, normalization, String merge or contour repair occurred.

## Qualification

{table(['Source','All lines','Original ready','Literal32 eligible','Literal32 ready','Ready reference characters'],qrows)}

The minimum-five-in-each-source prediction is **{qualstatus}**. Every85original line and exact reference remains, including original25eligible lines. Eligibility accepts documentary apostrophe and colon already specified by E170, excludes all<>[]()/markers and other undeclared codepoints, and retains whole-line exclusions/time/geometry caps. [Reason counts](../results/E174/v1/reason_counts.json), [qualification summary](../results/E174/v1/qualification_summary.json).

{('The qualification gate passed and every eligible line entered conditional recognition.' if gate else 'The qualification gate failed, so no recognition inference, new JPEG loading or feature recomputation occurred on either source. The zero output count and empty metric rows are bookkeeping, not a model accuracy result. The rules were not widened to rescue this failure.')}

## Conditional reading, beam32

{table(['Arm','CAL01 CER','CAL02 CER','Exact lines'],rows)}

CER counts character edits divided by references and can exceed100%. Previously qualified source groups and documentary identities do not establish independent scribes, historical allograph fidelity or a representative population. Both paired and wrong-target-trained arms remain; no model winner is chosen.

## Conditional matched-white controls

{table(['Arm','Decoder','Nonempty answers','Insertions'],white)}

Whites are construction-level synthetic controls matched to each eligible time length; they are not natural page backgrounds or independent manuscript samples. Empty-reference CER is undefined.

- Training correspondence transported in each source, both architectures: **{status('transport_prediction_pass')}**.
- Every paired source beamCER<=50%: **{status('source_fit_prediction_pass')}**.
- All paired matched-white answers empty: **{status('matched_white_refusal_prediction_pass')}**.
- Conditional joint readiness: **{status('primary_engineering_prediction_pass')}**.

## Verification and limits

{v['fixture_tests']} unchanged fixtures pass. Independently checked85DOMqualifications/{v['raw_spans_verified']}raw spans preserve all25original labels; {v['scalar_features_verified']}scalar features, {v['outputs_verified']}outputs,32source/white metrics and32subset metrics are verified. {v['graph_probabilities']}selected/reference graph probabilities and{v['pruned_bounds']}beam bounds are checked. The original E172modelhash is unchanged before/after; {v['prior_unique_hash_checks']}priorsealedpaths pass. [Validation](../results/E174/v1/validation.json), [summary](../results/E174/v1/summary.json), [metrics](../results/E174/v1/metrics.json), [subsets](../results/E174/v1/subset_metrics.json). Gates and unmeasured outcomes are distinguished explicitly.

No externalFINAL,unselected,author-test or native content is used. No language/cipher/translation, actualglyph certification or rights upgrade is claimed. No GPU,Azure,publication or contact. Earlier source-policy failures and old models remain immutable.

## Next step

[Deterministic natural-page candidate controls](../experiments/E175_design_brief.md) can challenge synthetic-only refusal within existing FIT images, with provisional visual annotations frozen before scores. [Source-free recurrent mathematics](../experiments/E176_recurrent_design_brief_v2.md) is a separate pre-CAL FIT-derived direction and requires numerical qualification before any fitting. Neither direction may retroactively repair this evaluation.

## Plain-language explanation

We applied the practice-defined label rules to two manuscript pages that we had already opened for an earlier check. We kept the readers fixed and did not change rules to make those pages easier. One page provides {sources[0]['ready_rows']}ready lines and the other {sources[1]['ready_rows']}.

{('Both pages met the minimum, so we measured all the fixed readers on every eligible line. The tables retain every model and failed check; this is a follow-up on previously inspected material, not an untouched final test.' if gate else 'Our rule required at least five lines from each page. That check failed, so we did not ask the readers to guess text on the easier survivor page. This result tells us that the planned evaluation is still not ready, not whether the readers work or fail on a new manuscript.')}

{('The correctly paired readers still made about '+str(round(100*next(z['source_macro_CER'] for z in load(O/'macro_metrics.json') if z['arm']=='paired_coarse' and z['mode']=='beam32')))+' to '+str(round(100*next(z['source_macro_CER'] for z in load(O/'macro_metrics.json') if z['arm']=='paired_fine' and z['mode']=='beam32')))+' character edits per 100 reference characters, averaging the two pages equally. They beat readers trained on deliberately wrong pairings, but missed the required reading standard and produced no exactly correct line. This is evidence of some transferable image information, not a usable reader.' if full else 'Reading accuracy was not measured because the qualification gate failed.')}

The calculation and preservation checks passed, and no model was trained on these pages. Next we will investigate natural page regions and check the mathematics of a reader that can use wider image context. Physical glyph labels and source independence remain uncertain. No Voynich word has been deciphered.
'''
p.write_text(text,encoding='utf-8');dump(O/'report_tables.json',dict(qualification_rows=qrows,reading_rows=rows,white_rows=white));print(dict(report=p.as_posix(),qualification=qualstatus,accuracy_evaluated=full))
