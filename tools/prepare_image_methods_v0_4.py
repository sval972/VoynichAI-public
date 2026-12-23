"""Prepare an additive unpublished methods edition from sealed results only."""
from pathlib import Path
from datetime import datetime,timezone
import sys,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
for eid,version in (('E169','v3'),('E170','v1'),('E171','v1'),('E172','v1'),('E173','v1')):assert load(f'results/{eid}/{version}/validation.json')['status']=='pass' and load(f'results/{eid}/report_artifact_manifest.json')['status']=='pass'
O=Path('papers/image_controls/v0.4');assert not O.exists();O.mkdir(parents=True);rows=[];bindings={}
for eid,version,N,C in (('E169','v3',92,30),('E172','v1',176,32)):
 macro=load(f'results/{eid}/{version}/macro_metrics.json');totals=load(f'results/{eid}/{version}/background_totals.json')
 for arm in ('paired_coarse','paired_fine'):
  cer=next(z['source_macro_CER'] for z in macro if (z['arm'],z['mode'])==(arm,'beam32'));null=next(z['nonempty_outputs'] for z in totals if (z['arm'],z['mode'])==(arm,'beam32'));rows.append([eid,arm,str(N),str(C),f'{100*cer:.4f}%',str(null)])
 for file in ('summary.json','macro_metrics.json','background_totals.json','validation.json'):bindings[f'results/{eid}/{version}/{file}']=sha(f'results/{eid}/{version}/{file}')
for file in ('results/E170/v1/summary.json','results/E171/v1/summary.json','results/E173/v1/metrics.json','results/E173/v1/validation.json','results/E166/v1/qualification_summary.json','results/LR002/report_artifact_manifest.json'):bindings[file]=sha(file)
T='| Experiment | Paired arm | Practice lines | CTC classes | Equal-source beam CER | Nonempty backgrounds /80 |\n|---|---|---|---|---|---|\n'+'\n'.join('| '+' | '.join(row)+' |' for row in rows)
p=O/'manuscript.md';text=f'''# Practice reading, documentary labels and refusal in manuscript image models

Internal methods manuscript, version 0.4, 2026-10-03. Unpublished and not ready for submission. This additive edition preserves [version 0.3](../v0.3/manuscript.md) and all earlier results. Human authorship/review, broader novelty review, source redistribution rights and independent paleographic adjudication remain unresolved.

## Abstract

Known-script image reading provides a control for research on an unidentified manuscript, but fitting exported text is insufficient evidence of physical glyph reading. We extend earlier controls to four documentary training groups, literal punctuation, matched coarse/finer representations and generated writing-free backgrounds. A 92-line experiment achieves18.03%equal-source character error with a finer reader but emits characters on3of80background constructions. A distinct176-line,32-class experiment achieves46.50–46.59%and fails both per-source readiness and strict refusal. All weights, optimizer states and outputs are independently replayed. A fixed-weight diagnosis attributes each earlier finer-reader background answer to one nonblank local argmax frame; established CTC path-summing risks remain separate. These exposed engineering controls provide reproducible failures, not a language identification, decipherment or reliable unseen-source reader.

## Research question and contribution boundary

Can a reader learn image–export correspondence while also refusing to answer on writing-free inputs, and what must be kept separate before applying it to Voynich? The empirical contribution is a retained control suite, exact execution provenance and negative results under specified source and probability contracts. CTC, prefix beam decoding, bidirectional recurrent architectures and singleton alignment topology are established methods; no algorithm or combinatorial novelty is claimed.

The earlier edition documents poor new-picture transport after good practice fitting. The present edition does not rescue that result. It examines more exposed training material and a stricter null challenge, while preserving qualification failures, source uncertainty and external/native final closures.

## Documentary targets and representation

E160 preserves194whole lines from four metadata-selected FIT groups. Its original literal30-class policy qualifies92lines, with unequal source coverage. E168 inventories exclusions without normalizing them. E170 defines a separate documentary view accepting apostrophe and colon while retaining Hebrew letters, ordinary space and the supplied ligature. It excludes whole lines containing undeclared/editorial/fantasy markers rather than deleting signs. The resulting176lines comprise92unchanged original targets and84additions, distributed73/48/41/14across sources. Their3,917reference codepoints remain literal exports, not independently certified glyph labels.

The masks, aspect-preserved32-pixel gray view, RTL orientation for these known sources and two-pixel time steps remain fixed. Coarse features contain eight vertical bins and five contexts; finer features contain sixteen bins, from which the coarse bins can be recovered. Different hidden widths approximately match parameter counts. Changes in banding, width and scaling are joint interventions, not an isolated resolution cause. Supplied masks overlap and can include ink whose ownership has not been independently adjudicated.

E171 verifies the added numerical alphabet on101,472tiny exhaustive paths and independent derivatives before fitting. Arithmetic correctness is a prerequisite for interpreting a score; it cannot certify the source export or a physical mark.

## Registered practice and generated-background outcomes

{T}

CER is edits per reference character. The primary descriptive aggregate weights the four source rates equally; it is not a pooled-character rate. Both paired and mispaired training arms, both decoders and all membership subsets are retained in the linked reports. The two experiments change alphabet, dataset, initialization and optimization exposure jointly. The table is not a causal estimate of adding punctuation or a monotone learning curve on one fixed task.

E169 fixes600balanced rounds, fresh paired/mispaired coarse/fine arms and coefficient-4 empty supervision. The finer reader beats its wrong-label control in every source and meets its registered per-source reading marker. It still fails strict background refusal. E172 separately fits all176literal lines with feasible, genuinely different within-source donor labels, unchanged600-round budget and both architectures. Correct pairing beats wrong-label training, but two sources exceed50%CER in each paired architecture. Both architectures also emit nonempty answers on generated backgrounds. Joint readiness fails in both experiments.

The80background constructions include64reused recipe cases and16prospective Gaussian cases. Four prospective white rasters duplicate earlier controls;12nonwhite rasters use a new pinned seed. They are dependent engineered constructions, not an independently sampled rate of false reading on real paper. Empty-reference CER is undefined. Strong synthetic noise is not assumed representative of ordinary parchment texture.

## Two distinct routes to a false transcript

A complete CTC transcript sums admissible blank/repetition-collapse paths. Consequently, local blank preference is not the same decision as an empty complete transcript. E163–E164 demonstrate and independently verify this distinction. The singleton topology has explicit prior art in Zeyer, Schlüter and Ney's2021Lemma3.11; [LR002](../../../reports/LR002_CTC_RELIABILITY_REVIEW.md) reviews its scope. CTC itself is credited to Graves et al.2006. Pruned beam masses are lower bounds and do not provide exact global MAP or calibrated confidence.

E173 instead diagnoses every frozen E169background across allfourarms. All320emission matrices and640outputs match the original evaluation. The three paired-fine failures each contain exactly one position preferring a nonblank label; both greedy and beam decoders retain that answer. No positive singleton certificate with every frame preferring blank appears at this endpoint. Thus local score errors are observed in these cases, while the separate all-frame-blank accumulation mechanism is not observed here. A nonpositive singleton maximum does not exclude every longer competing transcript.

![All frozen background score preferences](../../../results/E173/v1/frame_and_sequence_preferences.png)

The mathematical preference for a label is not evidence that the constructed image contains a physical letter. No post-failure confidence cutoff or altered objective is presented as a validated remedy.

## Source-transfer and evidence gates

E166's original two-source CAL contract fails its volume gate:0/25ready lines versus a requirement of at least five in each source. No survivor-source recognition is reported as that experiment. CAL is now exposed for qualification and cannot be claimed pristine confirmation or used for fitting. Further evaluation must use a separately frozen policy and retain this failure.

Documentary keys do not establish independent scribes, labels do not certify historical allograph fidelity, and correct arithmetic does not settle image rights. ExternalFINALgroups, unselectedgroups, author-test and26native final groups remain computationally closed. FIT-only visual controls and future architecture development are adaptive research. No Voynich glyph was assigned a sound or meaning by these experiments.

## Reproducibility, limitations and next work

Full weights, Adam moments/step counts, sampler order, empty recipes, native checkpoint bytes, every output and failed storage attempt are preserved. E172 independently replays153,600updates and31full checkpoints, verifies2,048outputs,4,096sequence-graph probabilities and32,768beam bounds. E173 verifies9,280singletons by both independent graphs and direct interval sums. The replacement-storage resume retains seven mismatching copied files and restores only their exact previously expected Git blobs; subsequent guarded workers report no new storage events. This is provenance, not a filesystem-health guarantee.

Single fixed seeds, small models, dependent synthetic controls and unadjudicated labels limit inference. Practice fit, refusal, reading transfer and physical glyph evidence remain separate. Next steps are fixed source qualification/evaluation, natural-page challenges with provisional annotations frozen before scores, and source-free numerical checks for a wider-context reader. Any later training requires its own protocol, fixed budget and independent evaluation gates. Novelty and publication readiness remain open.

## Plain-language explanation

We are testing whether a reader can learn known writing and avoid making up a character on an empty picture. This is a control for future Voynich work, not a translation attempt.

The finer reader did better on one practice task but answered on three empty constructions. A new task with more literal practice lines, including punctuation, was harder: both readers needed about46.5character corrections per100reference characters and still failed the empty-picture check. Changing the task means these numbers cannot tell us that punctuation itself caused the difference.

We traced each earlier false answer to one small image position where the model preferred a character. We also kept a separate known mathematical risk: decoding can combine many possible routes to a character, so a strong blank score at each position is not a universal guarantee of an empty answer.

All calculations and saved training states have been checked, but that does not prove that source labels match every physical mark or that the reader works on a new manuscript. The next work is to test fixed readers on separately defined sources and real page regions. We have not deciphered Voynich.

## Primary method references and experiment records

- Graves et al.2006, [Connectionist Temporal Classification](https://www.cs.toronto.edu/~graves/icml_2006.pdf).
- Zeyer, Schlüter and Ney2021, [Why does CTC result in peaky behavior?, version2](https://arxiv.org/pdf/2105.14849v2).
- [E169](../../../reports/E169_FINER_BAND_REPORT.md), [E170](../../../reports/E170_PUNCTUATION_CONTRACT_REPORT.md), [E171](../../../reports/E171_EXPORT32_MATH_REPORT.md), [E172](../../../reports/E172_LITERAL_READER_REPORT.md), [E173 explanatory edition](../../../reports/E173_FROZEN_BACKGROUND_REPORT_explained.md).
'''
p.write_text(text,encoding='utf-8');dump(O/'evidence_bindings.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),source_hashes=bindings,table_rows=rows,original_v0_3_sha256=sha('papers/image_controls/v0.3/manuscript.md'),scope='additive unpublished synthesis of sealed development controls; no new experiment',manuscript_sha256=sha(p)));print(dict(path=p.as_posix(),rows=len(rows)))
