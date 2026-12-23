from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E221/v1');v=load(O/'validation.json');s=load(O/'summary.json');stats=load(O/'strata.json')
assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E221_fixed_candidate_trigram.py')
for tag in ('E221_fixed_candidate_trigram_v1','E221_independent_fixed_candidate_trigram_v1'):check_guard(tag)
assert (s['scores'],s['old_endpoint_scores_exact'],v['fixtures'])==(576,128,32)
table='\n'.join('| '+z['language']+' | '+z['kind']+' | '+z['arm']+' | '+str(z['order'])+' | '+str(z['truth_above_all_wrong_messages'])+'/4 | '+str(z['messages_wrong_endpoint_above_truth'])+'/4 | '+str(z['wrong_endpoint_comparisons_above_truth'])+' | '+str(z['retained_endpoint_correct_characters'])+'/480 |' for z in stats)
p=Path('reports/E221_FIXED_CANDIDATE_TRIGRAM_REPORT.md');assert not p.exists()
p.write_text(f'''# E221 — Richer context fixes the observed objective failures

2026-10-04. Registered diagnostic gates: **{s['gates']}**. Joint diagnostic gate: **{s['joint_objective_diagnostic_gate']}**. This experiment performs no key search.

## Question and frozen method

E218 recovered no complete messages with unknown random keys. Five natural matching-language guesses scored below their correct keys, while three wrong guesses scored above the correct keys. Those are different problems: missed opportunities in the search and mistakes in the objective.

E221 trains a fixed Laplace-one character-trigram model on exactly the same previously exposed E212 context-fit prefixes: 100,000 canonical characters per Latin/English language, same groups, source order, normalization and paragraph boundaries. The first-character and first-pair factors remain the old smoothed weights. No interpolation or outcome-selected coefficient is added. The per-position multiplier 23 is constant across these length-120 keys and cannot affect their ranking.

For each of the 16 requests, all four old matching-language endpoints, all four old wrong-language endpoints and the audit true key are scored under both languages and both orders. All origins and duplicate full keys remain. Distinct observed-symbol assignments are also reported, because unused symbols can have indistinguishable completions. Inserting the true key is a diagnostic intervention, not solver recovery.

## Results

Under matching trigram context, the true key strictly exceeds **every wrong saved endpoint in all eight natural messages**. The matching bigram score does so for five; it has a wrong endpoint above truth in three. That number falls from **3/8 to 0/8** for this frozen candidate collection. Both Latin and English separately have 4/4 passing trigram comparisons. All scientific diagnostic gates pass.

| Source | Kind | Model arm | Order | Truth above all wrong endpoints | Messages with wrong above truth | Wrong comparisons above truth | Correct characters of chosen saved endpoint |
|---|---|---|---:|---:|---:|---:|---:|
{table}

The final column chooses among the eight old endpoints only, excluding the injected true key. No saved endpoint becomes an exact message merely by rescoring. These are fixed-candidate agreement counts, not a new solver's accuracy. Shuffled controls retain high-scoring wrong assignments; their source order has deliberately been destroyed. Wrong-language controls remain separate. Neither control establishes a native language classifier.

## Independent verification and limitations

All **576** exact scores agree with independent literal position scoring. All **128** old endpoint scores reproduce E218 exactly. The verifier independently reconstructs eligible spans, canonical normalization, context prefixes, complete counts, smoothing weights, candidate origins, ranks and metrics. It imports neither the new model helper nor production key kernel. All **32** scientific fixtures pass. Both guarded phases finish without storage events. Source hashes, exposure, duplicate/tie diagnostics, failed alternatives and all controls are retained.

The correct keys were already available in an audit ledger. The true key may still lose to untested wrong keys, and the richer score can create additional local optima: E220's tiny generated trigram grid already contains local/global gaps. These reused FIT examples are not fresh heldout sources. Character normalization discards original spelling distinctions and word spaces. The supplied cipher family, token component structure and source language make this much easier than Voynich. No native key, mechanism or reading follows.

## Next step

Register E222 with the same request-only interface, four starts, strict search rule and fixed budget, changing only the qualified trigram objective. The solver must never read the true-key ledger. Compare exact message recovery, aligned character agreement, wrong-language/shuffled controls, convergence, and truth-versus-selected score after the search. Preserve the E218 failure unchanged.

## Plain-language explanation

**Question.** Does looking at three consecutive characters help the score recognize the correct letter assignments?

**Approach.** We compared the correct assignments with every wrong assignment saved by the earlier search, using the same permitted training text.

**Findings.** The richer score prefers the correct assignments in all eight natural examples. The older score preferred a wrong assignment in three.

**Limitations.** We gave this comparison the correct answer. A search still has to find that answer without being shown it, and other wrong answers might score even higher.

**Next step.** Run that search under fixed rules, with the correct answers kept out of its input. This is progress on controlled examples, not a Voynich translation.

[Protocol](../experiments/E221_fixed_candidate_trigram_diagnostic_protocol_v1.md), [all strata](../results/E221/v1/strata.json), [independent audit](../results/E221/v1/validation.json).
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_sha256=sha(__file__),numeric_facts=s,plain_language=True,oracle_diagnostic_not_recovery=True))
n=seal('E221',p.as_posix(),'E221 fixed-candidate trigram diagnostic passes: true keys exceed all eight saved wrong endpoints in all 8 natural messages versus 5/8 bigram; wrong-above-truth 3/8 ->0/8. All 576 scores/128 old scores/32 fixtures exact. Oracle inserted, no search or recovery claim. Register E222 same-budget hidden-key search.', ['tests/test_E221_trigram_helpers.py'],'adaptive previously exposed FIT fixed-candidate objective diagnostic; oracle insertion never solver recovery')
print(dict(status='sealed',paths=n))
