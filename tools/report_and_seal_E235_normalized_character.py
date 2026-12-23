from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E235/v1');v=load(O/'validation.json');s=load(O/'summary.json');ss=load(O/'strata.json')
assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E235_normalized_character.py')
assert (v['fixtures'],v['graph_replays'],v['exact_scaling_certificates'],v['normalized_rows'])==(73,64,128,1106)
guards=[check_guard(t) for t in ('E235_normalized_character_v1','E235_independent_normalized_character_v1')]
loss=[z for z in ss if z['rate']=='0.03']
table='\n'.join('| '+z['language']+' | '+z['kind']+' | '+('matching' if z['arm']=='MATCHING_TRIGRAM' else 'other')+' | '+str(z['old_edit_errors'])+' → '+str(z['edit_errors'])+' | '+str(z['old_exact_messages'])+' → '+str(z['exact_messages'])+' | '+str(z['improved_messages'])+' / '+str(z['regressed_messages'])+' |' for z in loss)
p=Path('reports/E235_NORMALIZED_CHARACTER_PARSE_REPORT.md');assert not p.exists()
p.write_text(f'''# E235 — Full parsing after removing the per-letter bonus

2026-10-04. Independent correctness audit passes. Registered joint recovery gate: **{s['joint_recovery_gate']}**. Five of six gates pass; strict matching-versus-other-language discrimination fails.

## Question and method

E234 showed that removing an implicit per-letter factor changes the ranking of saved wrong answers. Here we actually parsed all 64 original E228 known-key cases under the normalized character factors. The codebook, ciphertext, boundary rates, component channel and frozen language counts remain unchanged. We divided each start, pair and triple factor by 23, keeping every legal reachable history. Selection still maximizes a single path's score with a fixed lexical tie rule; it does not maximize summed probability across all paths that yield the same text.

## Results

All 32 zero-loss outputs remain exact, and all 64 true strings remain reachable. For natural text with 3% missing boundaries, the matching Latin arm improves from four edits to **zero**, with four exact messages. Matching English improves from four edits to **two**, with three exact messages. Pooled matching errors fall **8 → 2** over 960 characters. One English message that was previously correct now has two edits and length 119 rather than 120; preserving that regression matters.

| Source profile | Text kind | Scoring profile | Edits over 480 characters, old → new | Exact messages, old → new | Improved / regressed messages |
|---|---|---|---:|---:|---:|
{table}

The other-language arms now obtain the same natural-text error totals: zero for Latin source and two for English source. Therefore **matching_better_other_each is false**, and the full registered conjunction remains failed. These equal error totals do not imply equal scores, identical inferred language identity, or that the sources lack linguistic structure. The key was supplied, and code/channel constraints already carry substantial information.

Shuffled-text recovery also improves strongly, including cases with the other-language profile. That is useful for decoding a known cipher, but cannot serve as evidence of meaning or a language rejection test. Fourteen of sixteen matching zero/loss text-kind groups here are not independent research corpora; all cases reuse the same small adaptively exposed practice set.

## Independent checks and limitations

All **73 scientific fixtures** pass. The audit reconstructs the original literal book and frozen model, replays every output through the qualified sparse graph, checks **128 exact combined-mass scaling certificates**, and confirms all **1,106 normalized conditional rows**. Eight specified source cases have independent literal-edge forward checks of path counts, total and best weights, best-path counts, and true/selected masses. Edit distances, groups and gates are independently rebuilt. Full independent large lexical extrema remain unqualified, and replay shares the already qualified graph algorithm.

Guarded primary {guards[0]['seconds']:.2f}s; audit {guards[1]['seconds']:.2f}s; no new physical storage errors. This score is still a partial ideal channel, excluding finite-deck choices, code-selection/rejection probabilities and an explicit length/stopping model. It is not a calibrated semantic posterior. No native, CAL or FINAL data, new source, GPU, Azure, reset, publication or researcher contact were used. Active E233 remains unchanged under its registered old score.

## Next step

Complete E233's original unknown-key audit. A separately registered paired unknown-key test can then ask whether normalization also helps when the key is hidden, using exactly the same starts and ciphertexts. Retain E235's failed discrimination gate and its regression; do not promote known-key success into a manuscript language claim. Broader source controls and explicit rejection remain necessary before native use.

## Plain-language explanation

**Question.** Does removing the accidental bonus for extra letters improve actual decoding, rather than just a comparison between two old guesses?

**Approach.** We decoded the same encrypted practice passages again, supplying their key and changing only that bonus.

**Findings.** The appropriate models made two character errors instead of eight. One passage became worse. Models for the wrong language did equally well on these natural-text cases.

**Limitations.** We supplied the key. Much of the answer comes from the known coding rules, so this test cannot tell us what language Voynich uses.

**Next step.** Test the correction with the key hidden, then broaden the evidence and measure false confidence before applying anything to the manuscript.

[Protocol](../experiments/E235_normalized_character_protocol_v1.md), [all groups](../results/E235/v1/strata.json), [audit](../results/E235/v1/validation.json).
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_sha256=sha(__file__),plain_language=True,failed_discrimination_and_regression_retained=True,gates=s['gates']))
note='E235 normalized known-key full parse:matching natural loss LA0/480 edits/4 exact; EN2/480/3 exact, pooled8→2 but one English regression. JointFAIL because other-profile errors equal;73 fixtures/64 replays/128 scaling certificates/1106 rows exact. No native/language claim; E233 unchanged.'
n=seal('E235',p.as_posix(),note,[],'known-key full normalized-character parse; improvement with one regression, failed language-discrimination gate preserved')
print(dict(status='sealed',paths=n))
