from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E238/v1');s=load(O/'summary.json');v=load(O/'validation.json');ss=load(O/'strata.json')
assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E238_iid_emission_known_key.py')
assert v['fixtures']==89 and v['all128_graph_fields_replayed'] and v['all64_disabled_E235_fields_exact']
guards=[check_guard(t) for t in ('E238_iid_emission_known_key_v1','E238_independent_iid_emission_known_key_v1')]
table='\n'.join('| '+r['language']+' | '+r['kind']+' | '+('matching' if r['arm']=='MATCHING_TRIGRAM' else 'other')+' | '+str(r['old_edit_errors'])+' → '+str(r['edit_errors'])+' | '+str(r['old_exact_messages'])+' → '+str(r['exact_messages'])+' | '+str(r['improved_messages'])+' / '+str(r['regressed_messages'])+' |' for r in ss if r['rate']=='0.03' and r['emission_enabled'])
p=Path('reports/E238_IID_EMISSION_KNOWN_KEY_REPORT.md');assert not p.exists()
p.write_text(f'''# E238 — Glyph-choice probabilities do not improve matching natural-text recovery

2026-10-04. Independent audit passes. Registered joint recovery gate **FAILS** because strict pooled matching improvement is false; the other six gates pass.

## Question and method

We added E237's normalized IID glyph-choice probabilities to the E235 known-key score, changing no ciphertext, codebook, character counts, normalization, boundary rate, component prior or selection rule. Each of the original 64 cases has an enabled and a disabled emission arm, giving 128 outputs. Disabled arms reproduce every E235 semantic graph field exactly, except descriptive score-scope text.

This is a supplied-key test of an explicit surrogate for the preserved modern encoder. IID table draws and rejection-conditioned safe choices are not its original finite-deck likelihood. Both versions still lack a text-length/stopping model, and selection maximizes one path rather than combined-string mass.

## Findings

Matching natural-text loss cases remain **Latin0/480edits with4exact messages and English2/480with3exact**. Pooled matching edits remain **2 → 2**, so the preregistered strict improvement fails. All 64 zero-loss outputs are exact and all 128 true strings remain reachable.

| Source profile | Text kind | Scoring profile | Edits / 480 characters, old → emission | Exact messages, old → emission | Improved / regressed messages |
|---|---|---|---:|---:|---:|
{table}

For English-origin shuffled text, the matching model improves8→4edits in two messages without increasing exact counts. Its other-language model regresses2→4edits in one message, again without changing exact counts. The other displayed totals remain unchanged. These controls show why an added factor should not be promoted based on one favorable aggregate. Shuffled-text recovery under a supplied key is not semantic acceptance or language identification. E235's failed discrimination gate remains failed.

## Verification and limits

All **89 fixtures** and **128 graph replays** pass, with **64 exact disabled baselines**. The verifier independently rebuilds all 552 emission rows and 18,848 entries from literal source-table rows, confirms 1,106 normalized character rows, and checks eight fixed literal-forward cases including glyph, component, boundary and character factors. Numeric path totals, best weights, best counts, true/selected masses, edit distances, groups and gates match exactly. Replay shares the qualified graph algorithm; full independent large lexical extrema remain unqualified.

Guarded primary {guards[0]['seconds']:.2f}s; audit {guards[1]['seconds']:.2f}s; no new storage events, prior hashes exact. The same small adaptive practice corpus is reused. No hidden-key result entered model design; no native/CAL/FINAL, new corpus, GPU, Azure, reset, publication or researcher contact was used.

## Next step

Do not promote this surrogate as a recovery improvement on these natural cases. Continue the independently planned normalized hidden-key comparison. If uncertainty remains, distinguish objective preferences from search traps before changing context, channel dependence, length priors or search capacity. Any such intervention requires a separate frozen protocol and retains this negative result.

Source attribution: the preserved Michael A. Greshko v2 implementation and [Naibbe publication](https://doi.org/10.1080/01611194.2025.2566408); original copyright/license and versions remain intact. This is not a replication of the paper's native-manuscript claims.

## Plain-language explanation

**Question.** Does considering how often each glyph spelling is chosen fix the remaining practice-text errors?

**Approach.** We kept the supplied key and earlier settings, added only those spelling probabilities, and included an unchanged comparison arm.

**Findings.** The appropriate models still made two errors in the natural passages. Some scrambled-text guesses improved while another became worse.

**Limitations.** This simplified probability model does not fully match the encoder's dependent card draws, and better handling of scrambled text does not demonstrate meaning.

**Next step.** Keep this failed improvement test and examine the separately planned hidden-key scoring correction.

[Protocol](../experiments/E238_iid_emission_known_key_protocol_v1.md), [all groups](../results/E238/v1/strata.json), [audit](../results/E238/v1/validation.json).
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_sha256=sha(__file__),plain_language=True,negative_matching_and_shuffled_regression_preserved=True,gates=s['gates']))
n=seal('E238',p.as_posix(),'E238 IID emission known-key jointFAIL:matching natural LA0/480/4exact, EN2/480/3exact unchanged. Shuffled ENmatching8→4edits/other2→4regression.89fixtures/128replays/64disabled baselines/552emission+1106character rows exact. No native or language claim.',[],'paired known-key emission-factor test; failed strict improvement and shuffled regression preserved')
print(dict(status='sealed',paths=n))
