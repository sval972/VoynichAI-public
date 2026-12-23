from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E161/v1');summary=load(O/'summary.json');validation=load(O/'validation.json');assert validation['status']=='pass';p=Path('reports/E161_BALANCED_MULTISOURCE_REPORT.md');assert not p.exists();metrics=load(O/'metrics.json');macro=load(O/'macro_metrics.json');coverage=load(O/'sampling_coverage.json')['coverage'];cells=[]
def get(a,m,g):return next(z for z in metrics if (z['arm'],z['mode'],z['role'])==(a,m,g))
def cell(value,display,selector):cells.append(dict(value=value,display=display,source='results/E161/v1/metrics.json',selector=selector));return display
sources=['fit01','fit02','fit03','fit04'];names=['BnF héb. 1','BnF héb. 102','BnF héb. 103','BnF héb. 104'];arms=['paired_white','paired_varied','mispaired_white','mispaired_varied'];lines=['| FIT source | Qualified rows | Reference characters | Paired white CER | Paired varied CER | Mispaired white CER | Mispaired varied CER |','|---|---:|---:|---:|---:|---:|---:|']
for g,name in zip(sources,names):
 z=get('paired_white','beam32',g);vals=[cell(get(a,'beam32',g)['CER'],f"{100*get(a,'beam32',g)['CER']:.2f}%",dict(arm=a,mode='beam32',role=g,field='CER')) for a in arms];lines.append('| '+name+' | '+str(z['lines'])+' | '+str(z['target_codepoints'])+' | '+' | '.join(vals)+' |')
nulls=['| Arm | Greedy nonempty / 64 | Greedy inserted characters | Beam32 nonempty / 64 | Beam32 inserted characters |','|---|---:|---:|---:|---:|']
for a in arms:
 vals=[]
 for m in ('greedy','beam32'):
  for field in ('nonempty_outputs','decoded_codepoints'):
   z=get(a,m,'letter_free_background');vals.append(cell(z[field],str(z[field]),dict(arm=a,mode=m,role='letter_free_background',field=field)))
 nulls.append('| '+a.replace('_',' ')+' | '+' | '.join(vals)+' |')
macrotext='; '.join(a.replace('_',' ')+f" {100*next(z for z in macro if z['arm']==a and z['mode']=='beam32')['source_macro_CER']:.2f}%" for a in arms)
status=lambda b:'PASS' if b else 'FAIL'
varied_CER=[100*get('paired_varied','beam32',g)['CER'] for g in sources];varied_false=get('paired_varied','beam32','letter_free_background')['nonempty_outputs'];white_false=get('paired_white','beam32','letter_free_background')['nonempty_outputs']
text=f'''# E161: Balanced fitting and varied-background supervision

2026-10-03. [Frozen protocol](../experiments/E161_balanced_fit_protocol_v1.md), [summary](../results/E161/v1/summary.json), [independent replay](../results/E161/v1/validation.json), [final freeze](../results/E161/v1/final_model_freeze.json).

All four arms completed 200 rounds, 12,800 updates each (51,200 total), and all 1,248 planned evaluations. The registered four-source reading criterion **{status(summary['source_fit_prediction_pass'])}**; varied-input refusal criterion **{status(summary['background_refusal_prediction_pass'])}**; joint engineering prediction **{status(summary['primary_engineering_prediction_pass'])}**. This is training-only evidence, not an unseen-source evaluation or Voynich reading.

## Fixed comparison

The four models share initial weights, real example order, update counts, optimizer and decoder. Correct versus cyclically shuffled labels test whether fitting benefits from true image/export pairing. White versus varied empty supervision changes only the empty-example content. Varied supervision alternates pure white with independently seeded, generated constant gray, ramps or noise at matching sequence length. No letters were inserted into those controls.

All 92 qualified E160 rows remain FIT, including both eight-row groups. E160's original minimum-ten prediction remains failed. No manuscript substitution, target cleanup, feature change or CAL/FINAL acquisition occurred.

## Same-source reading

Beam32 character error rate (CER) counts minimum insertions, deletions and substitutions divided by reference characters. It does not report percent of passages understood or a calibrated correctness probability.

{chr(10).join(lines)}

Equal-source macro CER: {macrotext}. This weights the four source CERs equally; it is distinct from pooling all reference characters. Exact-line and greedy scores remain in the linked metrics.

![FIT reading and generated-background refusal](../results/E161/v1/fit_and_refusal.png)

The sampler gives each source 1,600 positive draws. Per-row exposure is 34–35 in fit01, 200 in fit02, 55–56 in fit03 and 200 in fit04. Every qualified row was sampled. Equal source weight does not mean equal exposure per row. These figures can motivate a separately registered budget test; they do not establish that insufficient training caused any failure. E153 used a different one-page dataset and objective, so its result is not a matched causal comparison with E161.

## Letter-free background outputs

The unchanged E156 grid contains 64 construction cases, including 16 repeated white cases and 52 distinct rasters. These controls were already known to the project; varied training covers the same background families/amplitudes with different noise seeds and source-matched lengths.

{chr(10).join(nulls)}

The paired varied arm emits one unsupported medial nun (U+05E0) on Gaussian noise at T=160, amplitude64, in both decoders. Every other paired varied construction case is empty; the strict zero-output prediction still fails. The mispaired varied arm is empty on all64cases, which does not make it a reader.

Empty-reference CER is undefined. Nonempty output and inserted-character counts measure false text on this finite constructed grid. Passing this grid would not establish refusal on real paper, drawings, unknown glyphs or unseen background families; failing it cannot estimate ordinary-paper prevalence.

## Interpretation and verification

**Observations:** the tables describe the fixed four-arm experiment and its registered failures or passes. No new source generalization was tested. The paired/white contrast and paired/varied contrast are finite engineering controls with one initialization and schedule.

**Inference:** background supervision can be assessed separately from reading fit because the four arms have matched real examples and update counts. Even successful background refusal cannot compensate for failed source reading. A future capacity or training-budget change must be explicitly labeled adaptive and evaluated on FIT before any frozen CAL request.

**Unresolved hypotheses:** optimization budget, input resolution, model capacity, source variation and export/image support may contribute to remaining reading errors. This experiment does not isolate those explanations. Catalogue identities do not certify independent scribes, and overlapping supplied contours are not physical glyph labels. Hebrew-letter exports may include Hebrew/Aramaic; no per-line language audit or Voynich language inference occurred. Historical allograph policy and rights remain qualified/unknown.

63 scientific fixtures pass. Independent sampler reconstruction, all {validation['training_empty_rasters_verified']:,} training raster hashes, separate chain-rule/Adam replay of {validation['replayed_updates']:,} updates and {validation['checkpoints_verified']} checkpoints pass. {validation['scalar_empty_feature_checks']} scalar feature checks have maximum difference {validation['maximum_scalar_feature_difference']:.3g}. All {validation['outputs_verified']:,} output scores, 40 aggregates, {validation['independent_graph_probabilities']:,} exact graph probabilities and {validation['pruned_prefix_bounds']:,} pruned-prefix lower bounds are checked. Mathematical CTC correctness is inherited from exhaustive/derivative fixtures; replay does not certify historical labels or glyph interpretation. Prior sealed hashes pass. No GPU/Azure, publication or researcher contact.

## Plain-language explanation

**Question:** Can a small image reader learn from several manuscript pictures and avoid inventing writing on blank-looking backgrounds?

**Approach:** We trained four matched versions. Two received the correct line labels and two deliberately received shuffled labels. Within each pair, one saw only white empty examples while the other also saw generated gray, shaded and noisy examples. Each manuscript group received equal training attention.

**Findings:** With varied-background training, the practice pictures still need between {min(varied_CER):.0f} and {max(varied_CER):.0f} character corrections per 100 reference characters. That model invented text in {varied_false} of 64 background construction cases with the probability decoder, compared with {white_false} for white-only training. The joint goal passes only if every practice group meets the reading threshold and the varied-background model stays silent on every generated background, with both decoding methods. Here the joint result is {status(summary['primary_engineering_prediction_pass']).lower()}.

**Limitations:** These are practice pictures and backgrounds whose general types were already known. We have not tested an unseen manuscript with this model. Equal attention per manuscript also means fewer repetitions per line in the larger groups. A good score here would still not identify Voynich's language or translate its symbols.

**Next step:** Use the verified failures to select one separately registered change, keeping unseen calibration and final manuscript groups closed until the reader and evaluation rules are frozen.
'''
p.write_text(text,encoding='utf-8');dump(O/'report_numeric_cells.json',cells)
