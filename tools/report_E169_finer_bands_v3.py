from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E169/v3');v=load(O/'validation.json');assert v['status']=='pass';s=load(O/'summary.json');assert s['full_budget_completed'];M=load(O/'metrics.json');A=load(O/'macro_metrics.json');p=Path('reports/E169_FINER_BAND_REPORT.md');assert not p.exists();groups=('fit01','fit02','fit03','fit04');arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine')
def metric(a,mode,g):return next(z for z in M if (z['arm'],z['mode'],z['role'])==(a,mode,g))
def macro(a):return next(z['source_macro_CER'] for z in A if (z['arm'],z['mode'])==(a,'beam32'))
h='| Model | FIT01 CER | FIT02 CER | FIT03 CER | FIT04 CER | Equal-source CER | Exact lines /92 |';rows=[[a]+[f"{100*metric(a,'beam32',g)['CER']:.4f}%" for g in groups]+[f'{100*macro(a):.4f}%',str(sum(metric(a,'beam32',g)['exact_lines'] for g in groups))] for a in arms];table=h+'\n|---|---|---|---|---|---|---|\n'+'\n'.join('| '+' | '.join(row)+' |' for row in rows);h2='| Model | Decoder | Reused false outputs /64 | Reused inserted labels | New-noise false outputs /16 | New-noise inserted labels |';r2=[]
for a in arms:
 for mode in ('greedy','beam32'):
  old=metric(a,mode,'reused_letter_free_background');new=metric(a,mode,'prospective_Gaussian_background');r2.append([a,mode,str(old['nonempty_outputs']),str(old['decoded_codepoints']),str(new['nonempty_outputs']),str(new['decoded_codepoints'])])
t2=h2+'\n|---|---|---|---|---|---|\n'+'\n'.join('| '+' | '.join(row)+' |' for row in r2);delta=100*(macro('paired_fine')-macro('paired_coarse'));status=lambda key:'PASS' if s[key] else 'FAIL';prefix=load('results/E169/v1/prefix_validation.json')
text=f'''# E169: Matched finer-band representation comparison

## Fixed question and design

Does retaining finer vertical image detail improve known-script practice reading when the parameter count and optimization budget are approximately matched? This adaptive FIT-only comparison implements the [pre-CAL frontend proposal](../experiments/FRONTEND_INFORMATION_BRANCH_v1.md), under [scientific protocol](../experiments/E169_finer_bands_protocol_v1.md), [original registration](../data/metadata/E169_preregistration.json) and [exposure](../data/metadata/E169_exposure.json). All 92 original eligible FIT lines and their literal whole-line targets remain unchanged. No punctuation or new source is introduced.

Both representations use the exact same supplied mask,32px aspect-preserving grayscale view,RTL direction,two horizontal pixels per time step,five context positions and bias. Coarse averages4 vertical pixels into8 bands:41features,64hidden,30classes,4,574parameters. Fine averages2 vertical pixels into16bands:81features,41hidden,30classes,4,581parameters. The difference is7parameters,0.153%. Coarse features can be recovered by averaging neighboring fine bands; the experiment independently checks that relation for every line.

This is a joint representation/hidden-width/initialization-scaling comparison. The smaller hidden layer and different input scaling prevent identifying a pure information-resolution effect. Source-free examples prove that finer bands distinguish some synthetic pixel patterns that coarse bands merge; other patterns still collide after within-band or horizontal averaging. Neither representation is a certified glyph-preserving map.

## Training and preserved execution interruption

All four arms begin with fresh seed20261003 within architecture; correctly matched and cyclically wrong-target arms share their architecture's initialization. The same8draws per source per round,donor references,varied empty recipes,fixed weight4,globalclip5 and clipped Adam are used. Exactly600unique rounds complete, with38,400updates per arm/153,600across arms and4,800real draws per source. No best checkpoint,alternative source,confidence threshold or noise-selected winner is chosen. Comparing these fresh models to earlier warm-started E165 endpoints would not isolate representation.

The first execution stopped at checkpoint160 with OSError9 during descriptor fsync. Its eight manifested checkpoints through140 and all failed artifacts remain in [v1 failure](../results/E169/v1/failure.json). Independent replay verifies140rounds/35,840unique updates. The failed pending160 archive has valid CRC but was not promoted to a saved endpoint. [Execution amendment](../experiments/E169_execution_amendment_v2.md) and [v2 registration](../data/metadata/E169_preregistration_v2.json) precede resumption from140 with all weights,Adam moments,counter8960,sampler queues and empty occurrence4480 restored.

Only the checkpoint writer uses a native Windows handle,write-through request and explicit native flush instead of descriptor fsync. Six writer fixtures and eight byte-identical probe copies pass. The remaining460rounds/117,760unique updates were independently replayed. The20post-saved attempted rounds/5,120updates are re-executed and do not enlarge the scientific600round budget. The I/O cause remains unknown and no filesystem-health claim follows. The independent prefix verifier's separate round-name shadowing error was retained and fixed in a new verifier version; no scientific feature or weights changed.

## Storage replacement and frozen inference v3

Windows storage errors caused the original evaluation to stop after319of1,376outputs; those bytes remain unchanged. The user reports replacing the physical storage and copying the project. D: now spans two500GBSSD devices; the former1TBdevice is E:. Initial resumed checks found no new errors on the project volume. This is an operational observation,not a durability guarantee. The11,293path copied-project audit found seven mismatching files. All seven rawcopies were preserved; exact expected Gitblobs were restored and allpaths rechecked. [Audit](../logs/storage_resume_2026_10_03/copied_project_integrity_audit.json) and [recovery](../logs/storage_resume_2026_10_03/exact_blob_recovery.json) record everyhash. The cause/date of those mismatches is unknown; no source version or scientific rule changed.

A separately versioned460round training-prefix verifier checks all24resumed checkpoints before [v3 execution amendment](../experiments/E169_execution_amendment_v3.md) and [v3 registration](../data/metadata/E169_preregistration_v3.json). Inference v3 performs zero weight updates and recomputes all1,376cases from the same600round state; the319old records match exactly apart from recorded elapsed time. The original partial evaluation is retained and never treated as a completed experiment.

## Frozen practice endpoint

{table}

Equal-source CER averages four source-specific edit rates. It is character corrections per reference character and can exceed100%,not a probability of correctness. Exact lines use the full reference. Mispaired readers are correspondence controls,not universal chance performance or independent scribal samples. These are exposed training pages; the four source sizes remain47/8/29/8 and references total1,816characters.

## Background refusal

{t2}

The old64-case grid is reused and exposed. The16Gaussian prospective constructions use seed169000+10000*T+A,four lengths and four amplitudes; four whites duplicate old constructions,leaving12new nonwhite rasters. All80constructions remain; there are64distinct pixel hashes. These are generated writing-free rasters,not a representative natural-paper population. Empty-reference CER is undefined,so insertions and nonempty output counts are reported.

![Matched practice reading and generated-background refusal](../results/E169/v3/finer_reading_and_refusal.png)

## Registered predictions

- Practice improvement: **{status('primary_practice_prediction_pass')}**, all fixed work,paired_fine equal-source beam CER <=paired_coarse minus2percentagepoints and strictly below mispaired_fine in each group. Observed signed fine-minus-coarse change: {delta:.4f} percentage points.
- Per-source practice readiness: **{status('source_fit_prediction_pass')}**, every paired_fine beam sourceCER<=50%.
- Strict background refusal: **{status('background_refusal_prediction_pass')}**, both paired_fine decoders empty on every generated background construction.
- Joint engineering readiness: **{status('primary_engineering_prediction_pass')}**, all preceding endpoints.

A failure remains a failure; we did not relax any margin or discard a noise case. Even a joint pass would apply only to these practice and generated-control endpoints,without reliable physical-glyph truth or unseen manuscript transfer. One shared initialization seed and finite dependent examples do not establish a population effect or calibrated reading confidence.

## Verification and exposure

{v['fixture_tests']}scientific fixtures pass. Independent scalar reconstructions checked184source feature blocks and {v['scalar_empty_feature_checks']} generated feature blocks,with maximum difference {v['maximum_scalar_feature_difference']:.3g}. Coarse source features exactly match E160 and both representations share the same image bytes/time length. Verified saved prefix: {prefix['checkpoints_verified']} checkpoints; resumed training prefix: {v['checkpoints_verified']}checkpoints. All1,376outputs,48metrics,2,752graph probabilities and {v['pruned_prefix_bounds']}beam bounds are checked,alongside {v['prior_unique_hash_checks']}prior sealed paths. [Prefix validation](../results/E169/v1/prefix_validation.json), [v3 validation](../results/E169/v3/validation.json), [metrics](../results/E169/v3/metrics.json), [all outputs](../results/E169/v3/final_outputs.jsonl), [summary](../results/E169/v3/summary.json) and [endpoint freeze](../results/E169/v3/final_model_freeze.json) preserve the result.

CAL text/pixels were not parsed for design,inference or fitting. Integrity checks read prior sealed bytes only for checksums. E166's failed qualification and zero recognition scores remain unchanged; its exposed CAL can never become fitting or pristine confirmation. ExternalFINAL,59UNSELECTED,author-test and26nativeFINAL stay computationally closed. No GPU or Azure resource was used.

## Next step

[E170's separate source-policy design](../experiments/E170_design_brief.md) qualifies an explicit literal colon/apostrophe export view from documentary anchors and the existing FIT metadata. E168's broad Unicode candidates include potentially editorial parentheses or fantasy slash signs and are not automatic acceptance. No label is normalized or stripped,and no previous failure or old view is replaced. A distinct future transport cohort still requires a frozen source/evaluation contract.

## Plain-language explanation

The current reader blurs a line into horizontal bands before trying to read it. We asked whether keeping more detail about how high each stroke sits would help. We compared two newly trained readers with almost the same number of adjustable weights,the same practice lines and the same amount of training. We also trained deliberately wrong-label copies and tested pictures containing no writing.

With each manuscript weighted equally,the coarse reader needs about {100*macro('paired_coarse'):.1f} corrections per100 reference characters,and the finer reader needs about {100*macro('paired_fine'):.1f}. The predeclared improvement check {'passed' if s['primary_practice_prediction_pass'] else 'failed'}; the strict no-invented-text check {'passed' if s['background_refusal_prediction_pass'] else 'failed'}. The tables retain the failed comparisons rather than hiding them. Keeping more picture detail also changes the reader's internal layout,so this cannot isolate only one cause.

Storage failures interrupted training and later evaluation. You replaced the storage; we checked the copied files, independently verified the completed training and finished evaluation from the same saved model. We kept the failed and partial files. This did not change any expected answer or choose a better-performing checkpoint.

These are pages the readers practiced on and artificial empty backgrounds,so they cannot show how well the system reads a different historical manuscript. They provide no Voynich translation or language identification. Next we will check a documented punctuation-preserving training contract,and later require a separate unseen-source test.
''';p.write_text(text,encoding='utf-8');dump(O/'report_tables.json',dict(practice_header=h,practice_rows=rows,background_header=h2,background_rows=r2,fine_minus_coarse_percentage_points=delta));print(dict(report=p.as_posix(),practice=s['primary_practice_prediction_pass'],refusal=s['background_refusal_prediction_pass']))
