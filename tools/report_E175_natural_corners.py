"""Render all corners, uncertainty and all eight arm/decoder outcomes."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
O=Path('results/E175/v1');v=load(O/'validation.json');assert v['status']=='pass';p=Path('reports/E175_NATURAL_CORNER_REPORT.md');assert not p.exists();A=load(O/'annotations.json');M=load(O/'metrics.json');counts=load(O/'annotation_counts.json');outputs=[json.loads(z) for z in (O/'outputs.jsonl').read_text(encoding='utf-8').splitlines()];arms=('paired_coarse','mispaired_coarse','paired_fine','mispaired_fine');modes=('greedy','beam32');lookup={(z['index'],z['arm'],z['mode']):z for z in outputs};fields=('visible_writing_or_marks','edge_binding_or_outside_paper','faint_or_undecidable','apparently_writing_free_paper')
def table(headers,rows):return '| '+' | '.join(headers)+' |\n|'+'---|'*len(headers)+'\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in rows)
summaryrows=[[z['arm'],z['mode'],z['candidate_nonempty'],z['provisionally_writing_free_cases'],z['provisionally_writing_free_nonempty'],'assessable, provisional only' if z['provisional_refusal_assessable'] else 'unassessable'] for z in M];caserows=[];margins=[]
for a in A:
 flags=', '.join(k for k in fields if a['annotation'][k]);answers=[]
 for arm in arms:
  for mode in modes:
   z=lookup[a['key'],arm,mode];answers.append(' '.join(f'U+{cp:04X}' for cp in z['predicted_codepoints']) or 'empty');margins.append(dict(case=a['key'],arm=arm,mode=mode,selected_minus_empty_log_probability=z['selected_minus_empty_log_probability']))
 caserows.append([a['key'],flags]+answers)
text=f'''# E175: Fixed natural-page corners with provisional labels

## Question, frozen scope and chronology

Can a fixed reader produce text on naturally occurring page regions when synthetic white controls remain empty? We retained all four exact 192-by-192 corners of each of the four existing FIT JPEGs. All 16 crops were chosen geometrically before reader outputs; none was moved, replaced or discarded. We also replayed the first eligible E172 line from each source, preserving its box, mask and reference. [Protocol](../experiments/E175_natural_corner_protocol_v1.md), [registration](../data/metadata/E175_preregistration.json), [exposure](../data/metadata/E175_exposure.json).

A single assistant reviewed the complete crop packet before any candidate features, logits or answers. The review was blind to these candidate outputs but knew the source and project context. Its complete ledger and hashes were committed before inference. [Annotations](../results/E175/v1/annotations.json), [freeze](../results/E175/v1/annotation_freeze.json), [local chronology](../logs/E175_annotation_freeze_commit.json). This is provisional visual evidence, not independent adjudication or gold truth. Uncertain and visibly marked corners remain in every result.

![All 16 fixed source corners](../results/E175/v1/corner_review_sheet.png)

## Observed annotations and answers

Overlapping annotation flags: visible writing/marks {counts['visible_writing_or_marks']}; edge, binding or outside paper {counts['edge_binding_or_outside_paper']}; faint/undecidable {counts['faint_or_undecidable']}; apparently writing-free paper {counts['apparently_writing_free_paper']}. These are descriptive counts of this exact reused packet, not population estimates.

{table(['Arm','Decoder','Nonempty among all 16','Provisionally writing-free cases','Nonempty within that subset','Subset status'],summaryrows)}

Answers on visible or uncertain marks are not called false text. Even a nonempty answer on provisionally writing-free paper remains a qualified observation because one reviewer can miss faint ink. Empty is an explicitly recorded hypothesis for every candidate, not an asserted correct label for every region. No true false-text rate or calibrated threshold is estimated. [All output probabilities and beam bounds](../results/E175/v1/outputs.jsonl), [metrics](../results/E175/v1/metrics.json).

## Complete case matrix

Column order retains coarse paired, coarse mismatched, fine paired and fine mismatched, with greedy then beam32 for each. Unicode codepoints are displayed to avoid implying phonetic readings. Empty denotes the selected zero-character transcript, not certified blank pixels.

{table(['Case','Frozen flags']+[arm+' '+mode for arm in arms for mode in modes],caserows)}

## Correctness checks and limitations

The primary completeness/replay prediction is **PASS**: all 160 outputs and all 32 positive-control replays match the frozen computation. {v['fixture_tests']} fixtures pass; all {v['pixel_crops_verified']} exact source crops, 16 ledger records and {v['scalar_features_verified']} scalar feature reconstructions are checked. {v['graph_probabilities']} independent CTC graph probabilities and {v['pruned_bounds']} pruned beam bounds agree; {v['prior_unique_hash_checks']} sealed earlier paths retain their hashes. [Validation](../results/E175/v1/validation.json), [summary](../results/E175/v1/summary.json).

Squares have only 16 feature steps, substantially shorter than many training lines; this challenge cannot establish refusal on long natural-paper regions. Corners often include edges, marks or dark scanning areas, and they do not represent a random background population. Source identity, rights and glyph truth remain unresolved. The original strict floating-point verifier failed after independent feature recomputation introduced tiny rounding differences. Its original code, registration and failed log remain preserved. [Versioned verification amendment](../data/metadata/E175_verifier_rounding_amendment_v2.json) permits1e-8 absolute score rounding while preserving exact transcript labels, beam order, counts, features and all original positive replays. The corrected verifier passes without any inference rerun. No storage event occurred.

No weights, frontend, normalization, threshold, selected model or source labels changed. No CAL, native, FINAL, unselected or author-test material entered this diagnostic. No GPU, Azure, publication or researcher contact.

## Next step

Numerically qualify the already documented [recurrent architecture](../experiments/E176_recurrent_design_brief_v2.md) without manuscript data before a separate FIT-only training experiment. Natural-paper refusal will still require independently adjudicated, prospectively fixed regions spanning relevant lengths. This packet cannot supply that certification.

## Plain-language explanation

We wanted to check whether real page texture could make the reader invent text. We took the same four corners from each practice page and described what was visible before asking the models for answers. Some corners contain marks or page edges, so they cannot honestly be treated as clean blank paper.

The table shows every answer, including uncertain cases. Each correctly paired reader returned a nonempty answer on {next(z['candidate_nonempty'] for z in M if z['arm']=='paired_coarse' and z['mode']=='beam32')} (coarse) and {next(z['candidate_nonempty'] for z in M if z['arm']=='paired_fine' and z['mode']=='beam32')} (fine) of the 16 boundary crops. Because these regions include edges or unresolved marks, this does not establish that either answer is invented text. The apparently writing-free subset contains {counts['apparently_writing_free_paper']} corners; its results describe only this small, provisionally reviewed set. Reading nothing on a crop would not prove that the reader always refuses blank pages, and reading something on a marked crop would not automatically be a false answer.

The calculation checks passed, and replaying old practice lines gave exactly the old answers. No new training occurred. Next we will check a model that can use context across an entire line, while keeping image accuracy and invented-text controls separate. No Voynich text has been translated.
'''
p.write_text(text,encoding='utf-8');dump(O/'report_tables.json',dict(summary_rows=summaryrows,case_rows=caserows,probability_records=margins));print(dict(report=p.as_posix(),cases=16))
