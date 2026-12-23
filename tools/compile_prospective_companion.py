from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
O=Path('results/E129/v1');assert not O.exists();O.mkdir(parents=True)
r=load('data/metadata/E129_preregistration.json');assert sha(r['protocol'])==r['sha256']
for p,h in r['inputs'].items():assert sha(p)==h
source='results/E128/v1/summary.json';S=load(source);cells=[];tables=[]
def cell(table,row,keys,fmt='.6f'):
 x=S
 for k in keys:x=x[k]
 shown=format(x,fmt);cells.append(dict(table=table,row=row,source=source,source_sha256=sha(source),selector=keys,value=x,format=fmt,display=shown));return shown
def row(table,label,keys):
 values=[cell(table,':'.join(label),k,f) for k,f in keys];tables.append(dict(table=table,label=label,numeric_cells=values));return '| '+' | '.join(label+values)+' |\n'
s='''# Prospective native validation companion to the boundary methods manuscript

Internal additive companion v0.1,2026-10-01. The [original manuscript](../v0.1/manuscript.md) and [Arabic developmental companion](arabic_v0.1.md) are preserved unchanged. This companion records E127-E128. It is not submitted or peer reviewed. No language, causal mechanism, sound mapping or translation is established.

## Abstract

After extensive training-only development, a compact diagnostic adjusts the next initial q-event probability using the previous final y-event, preserving the relative probabilities of all other targets. Four models and the complete evaluation contract were frozen before selected parsing of eighteen permitted native validation physical groups. The registered pooled CTX-minus-QY gain prediction passes in both witnesses and both representations. Predeclared secondary summaries show positive compact gains in A/B strata, but negative additional full-EDGE gains in the STA A stratum. This establishes scoped transport of a fixed predictive diagnostic and motivates careful separation of complexity, subgroup heterogeneity and interpretation.

## Task, contract and source limits

The target is the next word's initial transcription unit conditional on supplied adjacent lengths capped at three and position within nonoverlapping four-word windows. CTX uses these supplied controls; QY adds the binary q/y relation; EDGE uses the full previous ending. This is conditional prediction with supplied word information, not an unconstrained generative character model. EVA q/y and source-specific STA equivalents are labels, not known phonemes.

Use the unchanged alpha1/2,strength20, training-derived vocabulary and UNK. All existing strict training windows enter once; no validation-based selection occurs. IT and ZL pools differ in source coverage and inherit their own transcription histories. EVA/STA are dependent representations; witness agreement is not independent manuscript replication. Fitting budget differs from earlier development draws, and native/Arabic tasks at different fitting budgets are not matched language tests.

Eighteen permitted groups are exposed by this evaluation. Ten known-public validation groups were excluded as whole groups. Unlocated historical/public aggregate exposure remains unresolved. Final26native test groups remain computationally closed; Arabicbook2 remains reserved at E129. These claims describe project access, not historical ignorance. The full physical split47/28/26 remains unchanged.

## Registered primary outcome

Losses and gains are bits per target. Positive CTX-minus-QY favors the compact feature; lower loss is better. Primary scores retain unknown targets.

| Config | Targets | CTX loss | QY loss | EDGE loss | CTX minus QY |
|---|---:|---:|---:|---:|---:|
'''
for c in S:s+=row('primary',[c],[([c,'scores','ALL','n'],'d')]+[([c,'scores','ALL','loss',m],'.6f') for m in ['CTX','QY','EDGE']]+[([c,'scores','ALL','gains','CTX_minus_QY'],'.6f')])
s+='''
All four registered inequalities pass, and all four readiness thresholds pass. This result cannot revise the failed developmental/control predictions elsewhere. It is one scoped prospective experiment; the four views are not four independent tests. Reusing these groups for a subsequent model would make that analysis adaptive.

## Registered group and known-target summaries

| Config | Equal-group compact gain | Positive groups /18 | Known-only compact gain | Unknown targets |
|---|---:|---:|---:|---:|
'''
for c in S:s+=row('groups',[c],[([c,'folios','macro'],'.6f'),([c,'folios','positive_groups'],'d'),([c,'scores','KNOWN','gains','CTX_minus_QY'],'.6f'),([c,'unknown_targets'],'d')])
s+='''
Equal-group means are positive, but not every physical group benefits. Both pooled and equal-group fixed-score bootstrap percentile ranges are positive in all four views. They are descriptive conditional resampling of the observed eighteen groups, not calibrated population confidence, independent evidence, a p-value or a measure of decipherment progress. Unknown counts are low and do not drive the primary sign.

## Registered secondary Currier summaries

| Config | Currier code | Targets | CTX minus QY | QY minus EDGE |
|---|---|---:|---:|---:|
'''
for c in S:
 for k in ['A','B']:s+=row('Currier',[c,k],[([c,'Currier',k,'ALL','n'],'d'),([c,'Currier',k,'ALL','gains','CTX_minus_QY'],'.6f'),([c,'Currier',k,'ALL','gains','QY_minus_EDGE'],'.6f')])
s+='''
Compact gains are positive in both strata. The larger model's increment is negative in the A stratum under STA for both witnesses, while positive in B. This is a predeclared secondary observation, not a new subgroup superiority test or post-result model-selection rule. Raw I-code and context summaries, unsupported cells, negative folio effects, tails and uncertainties are retained in the complete E128 ledgers. Overlapping metadata and coverage prevent a causal topic/scribe/language attribution.

![Frozen prospective summary](../../../results/E128/v1/prospective_summary.png)

## What the result permits

Observation: the locked compact diagnostic improves pooled prediction on the permitted reserved subset. Inference: training-page-specific fit alone cannot explain this entire success. Hypotheses about morphology, encoding, text generation, allography and layout remain possible. Speculation about Hebrew/Arabic or a juniper reading has no new semantic support here.

The q/y boundary relation and broader low-entropy/positional structure have prior art, documented in the original manuscript and [E109 audit](../../../reports/E109_BOUNDARY_LITERATURE_REPORT.md). A frozen transport check does not itself establish publication novelty. A possible methods contribution lies in the explicit task, exact finite-model checks, known-answer/false-positive controls, preserved negative outcomes and transparent exposure. Those claims require independent scholarly review before submission. The inaccessible-article and version limits in the earlier audit remain unresolved.

Do not use the final native test set merely to repeat the same successful statistic. Reserve it for a materially stronger mechanism or complete fixed reading with prospective failed-alternative coverage. Separately freeze a control evaluation of the already fitted Arabic models on book2, without lexical clue searches, feature/model tuning or editing-policy rescue.

## Plain-language explanation

The model learned one small relationship between neighboring words. We froze it, then tested it on reserved manuscript pages. The relationship helped across both transcriptions and both ways of splitting the signs into units.

This makes the pattern more credible beyond our training material. It does not tell us what the words mean. We supply word lengths and positions, and the model only predicts an initial sign. Some pages do not improve, and the larger model performs worse in one subgroup.

The useful research-paper result is therefore about how to test claims carefully. It also preserves the reasons not to mistake good prediction for translation. Next we will make a fixed comparison on a reserved part of known Arabic medical text. The final manuscript test pages stay reserved for a stronger future explanation or reading.

## Reproducibility

[E127 preparation](../../../reports/E127_PROSPECTIVE_PREPARATION_REPORT.md); [E128 result](../../../reports/E128_PROSPECTIVE_VALIDATION_REPORT.md); [E129 protocol](../../../experiments/E129_synthesis_protocol_v1.md); [numeric source ledger](../../../results/E129/v1/cells.json). Independent E128 replay checks every original target and exact rational probability, all predeclared summaries and the immutable model/code/source lock. The new companion only summarizes already sealed results and opens no text.
'''
# Preserve the actual prior-art report path without altering the claim.
p=Path('reports');matches=list(p.glob('E109*REPORT.md'));assert len(matches)==1
s=s.replace('../../../reports/E109_BOUNDARY_LITERATURE_REPORT.md','../../../'+matches[0].as_posix())
p=Path('papers/boundary_prediction/companions/prospective_v0.1.md');assert not p.exists();p.write_text(s,encoding='utf-8')
dump(O/'cells.json',cells);dump(O/'tables.json',tables);dump(O/'completed.json',dict(created_utc=datetime.now(timezone.utc).isoformat(),compiler_sha256=sha(__file__),companion=p.as_posix(),companion_sha256=sha(p),numeric_cells=len(cells),table_rows=len(tables),new_text_exposure=False));print(len(cells),len(tables))