from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E167/v1');v=load(O/'validation.json');assert v['status']=='pass';s=load(O/'summary.json');assert s['full_completed'];M=load(O/'metrics.json');A=load(O/'macro_metrics.json');I=load(O/'intervention_manifest.json');p=Path('reports/E167_MASK_SUPPORT_REPORT.md');assert not p.exists();groups=('fit01','fit02','fit03','fit04');supports=('full','unique','ambiguous')
def metric(a,g,k):return next(z for z in M if (z['arm'],z['mode'],z['role'])==(a,'beam32',g+':'+k))
def macro(a,k):return next(z['source_macro_CER'] for z in A if (z['arm'],z['mode'],z['support'])==(a,'beam32',k))
header='| Model | Support | FIT01 CER | FIT02 CER | FIT03 CER | FIT04 CER | Equal-source CER |';rows=[[a,k]+[f"{100*metric(a,g,k)['CER']:.4f}%" for g in groups]+[f'{100*macro(a,k):.4f}%'] for a in ('paired_1','mispaired_1','paired_4','mispaired_4') for k in supports];table=header+'\n|---|---|---|---|---|---|---|\n'+'\n'.join('| '+' | '.join(row)+' |' for row in rows)
profiles=[]
for g in groups:
 full=[z for z in I if z['source']==g and z['support']=='full'];unique=[z for z in I if z['source']==g and z['support']=='unique'];ambig=[z for z in I if z['source']==g and z['support']=='ambiguous'];total=sum(z['support_pixels'] for z in full);u=sum(z['support_pixels'] for z in unique);a=sum(z['support_pixels'] for z in ambig);assert u+a==total;profiles.append(dict(source=g,rows=len(full),full_support_pixels=total,unique_support_pixels=u,ambiguous_support_pixels=a,ambiguous_fraction=a/total,empty_unique=sum(z['empty_support'] for z in unique),empty_ambiguous=sum(z['empty_support'] for z in ambig)))
h2='| Source | Retained lines | Full support pixels | Ambiguous fraction | Empty unique masks | Empty ambiguous masks |';r2=[[z['source'],str(z['rows']),str(z['full_support_pixels']),f"{100*z['ambiguous_fraction']:.4f}%",str(z['empty_unique']),str(z['empty_ambiguous'])] for z in profiles];t2=h2+'\n|---|---|---|---|---|---|\n'+'\n'.join('| '+' | '.join(row)+' |' for row in r2);delta=100*(macro('paired_4','unique')-macro('paired_4','full'));status=lambda key:'PASS' if s[key] else 'FAIL'
text=f'''# E167: Frozen FIT mask-support sensitivity

## Question and scope

Does the practice reader retain its useful signal when supplied pixels shared by overlapping line masks are removed? This is a diagnostic intervention on the same 92 adaptive FIT lines used for E165, with all four round800 readers frozen. [Protocol](../experiments/E167_mask_support_protocol_v1.md), [registration](../data/metadata/E167_preregistration.json) and [exposure](../data/metadata/E167_exposure.json) precede inference. No optimization, source acquisition, transcription repair or physical-glyph certification was performed.

Coverage uses all 194 valid supplied FIT masks, including lines excluded from recognition by transcription or feasibility screening. Each original mask is split into support assigned only to it and support assigned to two or more masks. The two pieces are disjoint and exactly reproduce its original support. Source boxes, aspect ratio, time length, preprocessing, editorial references and decoders remain fixed; only erased pixels become white. The full reference remains even when an intervention removes all support. These masks are annotation support, not known glyph ownership.

## Support removed

{t2}

Counts refer to summed annotation pixels of the 92 retained rows. Shared pixels can contribute to more than one row, and white pixels also count as support. They are not estimates of distinct physical ink, letters or manuscript area. No observed overlap threshold was used to omit rows.

## Frozen reader results

All 2,208 outputs completed: four models, two decoders and three support conditions on every retained line. The table shows beam32; [all metric rows](../results/E167/v1/metrics.json) retain both decoders. Mispaired models received deliberately wrong whole-line labels during earlier fitting and are controls for correspondence, not a universal chance baseline.

{table}

Equal-source CER gives each of the four documentary groups equal weight. It counts character edits per reference character, including insertions, deletions and substitutions, and can exceed 100%. All targets remain the same whole-line editorial references. This is exposed practice performance and artificial pixel erasure, not unseen-source accuracy or a model confidence measure.

![Frozen readers under annotation-support interventions](../results/E167/v1/support_sensitivity.png)

## Registered endpoints and interpretation

Primary endpoint: **{status('primary_pass')}**. Paired_4 unique-support macro CER must be no more than 10 percentage points above full support and strictly below mispaired_4 unique support in every group. Its observed macro change is {delta:.4f} percentage points. Secondary endpoint: **{status('secondary_pass')}**. Paired_4 ambiguous-support macro CER must be at least as high as its unique-support macro CER.

A failure under erasure does not show that shared pixels belong to neighboring writing; arbitrary removal can destroy a target's real strokes and alter local context. Conversely, success on the remaining piece would show retained model information without certifying source annotations, a historical reading, or freedom from other confounds. The registered margin is an engineering tolerance and not a population effect threshold. We did not select a better support condition or change model, target, threshold, source subset or confidence rule from this result.

## Independent verification

{v['fixture_tests']} scientific fixtures pass. An independent per-pixel coordinate accumulation rebuilt coverage of all {v['independent_coverage_masks']} masks; all {v['independently_verified_features']} intervention features were reconstructed by separately reduced bands/context calculations, with maximum difference {v['maximum_scalar_feature_difference']:.3g}. Original features exactly match E160. All {v['original_E165_outputs_matched']} full-support outputs match their E165 parent outputs. Every {v['outputs_verified']} transcript,96 metric rows,24 macro rows,{v['independent_graph_probabilities']} graph probabilities and {v['pruned_prefix_bounds']} pruned beam bounds were checked, alongside {v['prior_unique_hash_checks']} prior sealed paths. [Validation](../results/E167/v1/validation.json), [summary](../results/E167/v1/summary.json), [manifest](../results/E167/v1/intervention_manifest.json) and [outputs](../results/E167/v1/outputs.jsonl) preserve the endpoint.

Integrity checks necessarily read sealed bytes for checksums, including prior evaluation artifacts; CAL text or pixels were not parsed for design or inference. E166's qualification failure remains unchanged and its exposed CAL cannot become fresh confirmation or fitting material. External FINAL,59 UNSELECTED,author-test and26 native FINAL remain computationally closed. No GPU or Azure resource was used.

## Next step

The [E168 design](../experiments/E168_design_brief.md) inventories exact decoded export codepoints and byte spans in these four FIT sources. It preserves editorial uncertainty and the existing alphabet; source policy is needed before a separate new reading contract. The previously drafted [frontend branch](../experiments/FRONTEND_INFORMATION_BRANCH_v1.md) remains a proposal. Neither initiative repairs or reruns the failed CAL endpoint.

## Plain-language explanation

Some manuscript line annotations overlap, so a reader may receive pixels also assigned to another line. We asked how much its practice reading changes if it sees only the unshared part, or only the shared part. We copied the original examples into these views, kept every expected answer unchanged, and used the existing readers without training them again.

The stronger-empty reader averages {100*macro('paired_4','full'):.1f} corrections per 100 reference characters with original support, {100*macro('paired_4','unique'):.1f} with only unshared support, and {100*macro('paired_4','ambiguous'):.1f} with only shared support, giving each manuscript equal weight. The predeclared retention check {'passed' if s['primary_pass'] else 'failed'}. The table includes the deliberately wrong-label readers as comparison controls.

Removing pixels can remove real strokes, so this experiment cannot decide which line owns a mark or justify fixing the annotation. These are pages the reader already practiced on; this is not a new-manuscript test and gives no Voynich translation. Next we will audit how the training transcriptions represent punctuation and editorial marks, keeping the original failed calibration test intact.
''';p.write_text(text,encoding='utf-8');dump(O/'report_tables.json',dict(metric_header=header,metric_rows=rows,support_header=h2,support_rows=r2,support_profiles=profiles,paired4_unique_minus_full_percentage_points=delta));print(dict(report=p.as_posix(),primary=s['primary_pass'],secondary=s['secondary_pass']))
