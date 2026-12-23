from pathlib import Path
from collections import Counter
import sys
sys.path.insert(0, str(Path.cwd()))
from tools.run_positional_inventory import load, dump, sha
from tools.research_checkpoint_helpers import check_guard, seal
O = Path('results/E234/v1')
s, v, rows = load(O/'summary.json'), load(O/'validation.json'), load(O/'rows.json')
assert v['status'] == 'pass' and v['verifier_sha256'] == sha('tools/verify_E234_length_scaling.py')
assert s['joint_scaling_qualification'] and (v['fixtures'], len(rows)) == (16, 192)
guards = [check_guard(t) for t in ('E234_length_scaling_v1', 'E234_independent_length_scaling_v1')]
counts = []
for scale in ([1,23], [1,1], [23,1]):
    subset = [r for r in rows if r['per_letter'] == scale]
    c = Counter(r['comparison']['relation'] for r in subset)
    counts.append((scale, c, sum(r['comparison']['relation'] != r['base_relation'] for r in subset)))
assert counts[0][2] == 26 and counts[1][2] == counts[2][2] == 0
table = '\n'.join('| '+str(a[0][0])+'/'+str(a[0][1])+' | '+str(a[1]['truth_above'])+' | '+str(a[1]['selected_above'])+' | '+str(a[1]['tie'])+' | '+str(a[2])+' |' for a in counts)
p = Path('reports/E234_LENGTH_FACTOR_DIAGNOSTIC_REPORT.md'); assert not p.exists()
p.write_text(f'''# E234 — An implicit length preference in the character score

2026-10-04. All six registered correctness gates pass. This is a frozen-candidate diagnostic, not a new decoding result.

## Question and approach

The E221 start, pair and triple weights are each 23 times a normalized conditional character probability. Multiplying every character factor by the same number leaves rankings unchanged when readings have the same length. When missing boundaries permit different lengths, that factor changes the preference for one reading over another.

We compared only the previously saved true string and selected string from all 64 E228 cases. Each string's combined path mass rescales exactly by lambda raised to its character count. The three registered multipliers are 1/23, 1 and 23. No candidate was newly decoded, searched for, or selected; no E233 outcome entered this diagnostic.

## Findings

| Multiplier per character | True string above selected | Selected above true | Tie | Relations changed from old score |
|---|---:|---:|---:|---:|
{table}

There are **26 reversals**, all at multiplier 1/23, all from the wrong selected string being above the true string to the true string being above the selected string. This includes the three wrong strings in the matching-profile natural-text cases at 3% boundary loss: one Latin and two English. The 38 equal-length cases remain tied for this pair at every scale; all 32 zero-loss cases belong to that group and were already exact.

The stronger multiplier 23 changes none of these frozen pair relations. This does not mean it is harmless over unexamined candidate strings. Nor do the 26 favorable reversals prove that normalized character probabilities will decode those cases correctly: another wrong string may outrank both saved candidates. The reported ties include exact-correct cases, and should not be counted as failures or ambiguity without examining their identities.

## Verification and scope

All 16 scaling fixtures pass. An independent verifier imports no production scaler and checks all **192 comparisons** by integer powers and crossproducts. The original relations at multiplier one and all 114 equal-length comparisons are exact. All **1,106 conditional rows** across the two frozen profiles sum exactly to one after division by 23. A constructed two-letter example independently proves that summed-path plaintext rankings can reverse under a common character factor.

Guarded primary {guards[0]['seconds']:.2f}s and audit {guards[1]['seconds']:.2f}s; no new physical storage errors. Earlier sealed inputs remain exact. The data are the same adaptively reused practice passages, not new held-out evidence. Normalized character conditionals are not a full encoder likelihood: the original finite-deck choices, rejection process, text-length/stopping prior and calibrated posterior remain unmodeled. No native, CAL or FINAL data, GPU, Azure, reset, publication or researcher contact were used.

## Next step

Register a complete known-key parse under the normalized character factors, retaining the original E228 scores and outputs as the unchanged paired baseline. Measure all outputs, including regressions and wrong-language/shuffled controls. Keep the active E233 unknown-key experiment frozen under its original score. Any later unknown-key change requires its own registration.

## Plain-language explanation

**Question.** Could our score reward a longer guessed reading simply because it contains more letters?

**Approach.** We kept the old answers fixed and removed a repeated bonus applied to each letter. We compared each old answer with the known correct answer in encrypted practice texts.

**Findings.** In 26 comparisons, removing that bonus made the correct answer score higher than the old wrong answer. The calculations passed independent checks.

**Limitations.** We have not searched for a new answer with the revised score. Other wrong answers could still score better, and this says nothing yet about the actual manuscript's language.

**Next step.** Run a separately registered decoding experiment using the revised score and count both improvements and failures.

[Protocol](../experiments/E234_length_scaling_protocol_v1.md), [all comparisons](../results/E234/v1/rows.json), [audit](../results/E234/v1/validation.json).
''', encoding='utf-8')
dump(O/'report_validation.json', dict(status='pass', report_sha256=sha(p), writer_sha256=sha(__file__), counts=[dict(scale=x, relations=dict(c), changed=n) for x,c,n in counts], plain_language=True, no_new_recovery_claim=True))
note = 'E234 frozen length-factor diagnostic qualified:16 fixtures/192 independent comparisons/1106 normalized rows exact. Removing factor23 reverses all26 wrong-above-truth frozen pairs; no new parse or corrected-recovery claim. E233 remains frozen under original score.'
n = seal('E234', p.as_posix(), note, ['src/statistics/length_scaling_certificates.py', 'tests/test_length_scaling_certificates.py'], 'fixed candidate length preference diagnostic; no search, new plaintext or native claim')
print(dict(status='sealed', paths=n))
