import sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from tools.run_positional_inventory import load,dump
v=load('results/E097/v1/validation.json');assert v['status']=='pass';rows=load('results/E097/v1/summary.json');audit=load('results/E097/v1/selection_audit.json');lines=['| View / key | Correct symbols | Correct / wrong / unknown words | Best ALL ranks / 4 | Best LENGTH ranks / 4 |','|---|---:|---:|---:|---:|'];aggregate=[]
for view in ['AR_LETTERS','EN_LETTERS','HE_FINAL','LA_EXPANDED']:
 a=next(x for x in audit if x['view']==view)
 for arm in ['U','O','ORACLE','ROTATE_U']:
  x=[r for r in rows if r['view']==view and r['arm']==arm and r['family']=='ALL'];y=[r for r in rows if r['view']==view and r['arm']==arm and r['family']=='LENGTH'];c=a['key_accuracy'][arm];d=dict(view=view,arm=arm,correct=sum(r['correct'] for r in x),wrong=sum(r['wrong'] for r in x),unknown=sum(r['unknown'] for r in x),all_best=sum(r['rank_numerator']==1 for r in x),length_best=sum(r['rank_numerator']==1 for r in y));aggregate.append(d);lines.append(f"| {view} / {arm} | {c['correct_symbols']}/{c['alphabet_size']} | {d['correct']}/{d['wrong']}/{d['unknown']} | {d['all_best']} | {d['length_best']} |")
table='\n'.join(lines);dump(ROOT/'results/E097/v1/report_aggregate.json',aggregate)
s=f'''# E097 - Word-order evidence survives incorrect keys

Completed 2026-09-27. Adaptive diagnostic on previously exposed artificial-cipher controls. No native Voynich text, new language ranking or translation claim.

## Plain-language explanation

We tested whether a strong word-order score means the program has found the right cipher key. We used passages whose real readings are known, compared previously selected keys with the correct key, and deliberately disrupted the key as an additional stress test.

The answer is no. An incorrect Hebrew key still made the original order beat every one of its shuffled comparisons. A nearly correct English key did so too. These keys preserve much of the original text, so the score can detect surviving structure while overlooking errors. More strikingly, one heavily disrupted Hebrew block got the best rank under unrestricted shuffling despite recovering no correct words. Preserving word lengths in the shuffled comparisons weakened that particular result.

This is useful progress in avoiding false decipherments, not a breakthrough in reading Voynich. The test detects a specific kind of order; it cannot certify every letter mapping or the meaning of the output. We will next apply the frozen diagnostic to already generated controls whose letters were redistributed across words and whose keys were optimized separately. That tests a different failure mode without changing the score to fit favorable outcomes.

## Design and selection audit

[Protocol](../experiments/E097_selected_key_order_protocol_v1.md). Four fixed arms per view: U is the E076 type-selected key; O is the E072 occurrence-selected key; ORACLE is the known constructed key; ROTATE_U adds one modulo the alphabet size to each U output index. The rotation is a bijection but not a model of all false-input mechanisms. No arm is selected by these results.

The frozen E079 query has 2,000 words per view in four 500-word book/block groups. Context resets at the original verse/block boundaries. Selection was reconstructed from four saved outputs per selected arm, including lower-start tie rules. Fitting/estimation/query IDs are disjoint, and selection predates query opening. The present query permutations cannot change frozen estimation requests or selected keys. E081 separately established exact order-blind request collisions. This is not a new optimizer replay or a fresh text evaluation.

Models are the unchanged E079 expanded-vocabulary bigrams. Candidate requests contain only IDs, groups, ciphertext lengths, candidate sets and unigram probabilities. Truth enters scoring audits after decoding. ALL shuffles whole records within segments; LENGTH only moves records among equal-length slots. Each family has 99 references plus the observed order, identical across arms. Exact rational products determine conservative ranks. Each arm is prespecified separately; no maximum across arms and no multiplicity/semantic-confidence claim is made.

## All prespecified results

{table}

Each correct/wrong/unknown triple totals 2,000 words. A best rank means observed order strictly exceeded all 99 references, not 99% confidence in a translation. Each rank count is out of four related 500-word groups, not four independent manuscripts. Identical keys are redundant controls: U equals ORACLE in Arabic, Hebrew and Latin; O equals ORACLE in English and Latin.

The English U key has 23/26 correct symbol assignments, but 8,174/8,184 correct character occurrences in these queries. The incorrect Hebrew O key has 23/27 correct symbols and 7,314/7,451 correct occurrences. Both have the best rank in every group under both families. Strong order evidence therefore coexists with real key errors. The Hebrew O arm recovers fewer correct words than ORACLE despite matching its rank pattern.

The poor Arabic O key has only 6/37 correct symbols and recovers 22/2,000 words. Its DEU block17 nevertheless has the best unrestricted rank; its length-conditioned rank is7/100. The rotated Hebrew key has zero correct symbol assignments and recovers zero words. Its DEU block16 has unrestricted rank1/100 and length-conditioned rank6/100, with 412/500 unknown outputs. These are finite observed failure cases, not estimates of a population false-positive rate. Testing many related arms/groups allows occasional extreme ranks even without semantic evidence.

Length conditioning did not make every reference uninformative: the better controls retained their order evidence. It also did not validate exact keys. This is consistent with the narrow conditional null rather than evidence of a defect in permutation arithmetic.

## Verification and limitations

[Independent verification](../results/E097/v1/validation.json) checks {v['exact_paths']:,} exact full paths, {v['word_predictions']:,} prediction positions, {v['group_scores']:,} group products and {v['rank_rows']} rank rows across {v['configurations']} configurations. Sixteen scientific tests passed before preparation; {v['prior_unique_hash_checks']:,} prior unique hashes passed. Candidate sets were rebuilt using count vectors; model counts, permutations and key accuracy were reconstructed separately. Actual U/ORACLE paths match sealed E079 results exactly. [Per-group key accuracy](../results/E097/v1/group_key_accuracy.json) and [selection audit](../results/E097/v1/selection_audit.json) preserve denominators.

All texts are reused modern Bible controls with supplied languages and related source material. The rotated arm is a constructed bad key, not newly acquired meaningless text. No historical spelling inference follows. No threshold is tuned; no native holdout, GPU or Azure resource is used. Results and code are preserved separately from the original studies.

## Next step

[Next design](../experiments/E098_design_brief.md): use the already sealed E082 redistributed-letter evaluation controls, their frozen selected keys and the unchanged model to check order specificity after input-specific key optimization. Preserve the natural comparison and all negative outcomes.
'''
(ROOT/'reports/E097_SELECTED_KEY_ORDER_REPORT.md').write_text(s,encoding='utf-8');print('report written')
