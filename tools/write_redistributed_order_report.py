import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,dump
v=load('results/E098/v1/validation.json');assert v['status']=='pass';rows=load('results/E098/v1/summary.json');ag=[];lines=['| View / input | Known candidates / 2,000 | Best ALL ranks / 4 | Best LENGTH ranks / 4 | ALL ranks | LENGTH ranks |','|---|---:|---:|---:|---|---|']
for view in ['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED']:
 for arm in ['NATURAL','NULL0','NULL1']:
  a=[r for r in rows if r['view']==view and r['arm']==arm and r['family']=='ALL'];b=[r for r in rows if r['view']==view and r['arm']==arm and r['family']=='LENGTH'];q=dict(view=view,arm=arm,known=sum(r['known'] for r in a),all_best=sum(r['rank_numerator']==1 for r in a),length_best=sum(r['rank_numerator']==1 for r in b),all_ranks=[r['rank_numerator'] for r in a],length_ranks=[r['rank_numerator'] for r in b]);ag.append(q);lines.append(f"| {view}/{arm} | {q['known']} | {q['all_best']} | {q['length_best']} | "+' / '.join(map(str,q['all_ranks']))+' | '+' / '.join(map(str,q['length_ranks']))+' |')
table='\n'.join(lines);dump(ROOT/'results/E098/v1/report_aggregate.json',ag)
s=f'''# E098 - Order scores on optimized redistributed-letter controls

Completed 2026-09-27. Adaptive reuse of sealed synthetic controls and frozen models; no new native text or decipherment claim.

## Plain-language explanation

We asked whether the word-order check still looks promising when letters have been scrambled across words and a solver has already searched for the best-looking key. These controls keep the original word lengths but have no assigned translation. We reused the same scoring method without changing it to favor the result.

The real-text controls consistently beat their shuffled comparisons. Most redistributed controls did not. However, one Latin control also got the best rank when shuffling was unrestricted, despite dictionary matches in only54 of500 slots. That rank weakened from1/100 to4/100 when the comparison preserved each word length. No redistributed block reached1/100 under the length-preserving comparison.

This is an encouraging distinction for these particular tests, with a clear warning attached: favorable-looking order evidence can arise on an input made by a nonsemantic construction. One extreme rank among many comparisons is not proof of a broken statistical test, nor does the absence of such ranks in one small control family give a reliable translation detector. The next step is independent historical evidence about how Hebrew manuscript transcriptions preserve or normalize letter forms.

## Frozen design

[Protocol](../experiments/E098_redistributed_order_protocol_v1.md). NATURAL is E076's previously exposed evaluation interval with its U selected key. NULL0/NULL1 are E082's two redistributed evaluation inputs per view, each with its own previously optimized key. The NULL labels refer only to these constructed inputs. The unchanged E079 expanded-vocabulary models are supplied the language. Neither fitting nor key search is rerun.

Each input has2,000 slots, grouped into four500-slot book/block units and segmented at the original verse boundaries. Slot IDs, book/block metadata, lengths and global character totals match the natural source. Redistributed rows have no target fields. The original natural words are never assigned as their plaintext truth. Candidate requests use ciphertext-derived candidates only.

The E082 selected keys were frozen before its synthetic evaluation generation. We reconstruct selection from the four saved start outputs, including tie handling. E082 already verified equal search effort per control; two controls per view double the pooled effort, and shared seeds do not create independent replications. The expanded vocabulary is a later frozen change from E082's earlier dictionary; resulting candidate rates need not equal the original E082 report.

ALL references shuffle records within segments. LENGTH restricts moves to equal-length slots. Both use99 references, conservative ties and a rank denominator100. Arrays are identical across NATURAL/NULL0/NULL1 because their slot structures and lengths match. We retain all ranks, rather than selecting the best input or a threshold.

## Results

{table}

Rank order in each row is DEU block12, DEU block13, NUM block12, NUM block13. Every rank has denominator100. Known means at least one dictionary candidate; it is not correct translation. Each group count is out of four related passages, not independent works.

All16 natural groups have rank1/100 under both reference families. Of32 redistributed groups, one has rank1/100 under ALL and none under LENGTH. These are descriptive counts; do not infer a population error rate or fit a pass/fail threshold to them. The exceptional Latin NULL0 DEU block12 has54 known and446 unknown slots, unrestricted rank1/100 and length-conditioned rank4/100. Length conditioning changes the question and does not guarantee a weaker rank for every group.

The full natural-only accuracy audit is retained in [natural accuracy](../results/E098/v1/natural_accuracy.json). No accuracy value is assigned to synthetic output. Input-specific key optimization produces many dictionary candidates but does not generally restore the order signal of the natural source in this finite family. Word-level repetition patterns are not preserved by redistribution; more plausible generated/copying mechanisms remain untested by this result.

## Verification and limits

[Independent validation](../results/E098/v1/validation.json) checks {v['exact_paths']:,} exact paths, {v['prediction_positions']:,} prediction positions, {v['group_products']:,} group products and {v['ranks']} ranks across {v['configurations']} configurations. {v['tests']} tests passed before preparation and {v['prior_unique_hash_checks']:,} prior unique hashes passed. All source slots, count-vector candidates, model states, reference permutations and path scores were reconstructed separately. Reference orders match across input arms.

This is an adaptive follow-up using modern related Bible texts, supplied language, already exposed passages and two fixed disruptions per view. The inheritance of natural lengths and segment boundaries can leave structural cues. A finite rank measures the specified comparison only. No evidence establishes a Voynich language, glyph identity, sound value, cipher family or translation. No native holdout, GPU or Azure resource was used.

## Next step

The [E099 design](../experiments/E099_design_brief.md) targets the missing primary transcription-policy document from the historical readiness audit. Close further tuning of these same score/control comparisons pending new evidence. Preserve both the useful separation and its exception.
'''
(ROOT/'reports/E098_REDISTRIBUTED_ORDER_REPORT.md').write_text(s,encoding='utf-8');print('report written')
