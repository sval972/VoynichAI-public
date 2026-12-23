from pathlib import Path
from collections import Counter
from fractions import Fraction as F
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E236/v1');s=load(O/'summary.json');v=load(O/'validation.json');ss=load(O/'strata.json');rr=load(O/'recovery_rows.json');mr=load(O/'model_rows.json');full=load(O/'full_neighbor_diagnostics.json')
assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E236_normalized_unknown_key.py') and (v['fixtures'],s['restarts'],s['zero_E233_rescaled_baseline_trials'],v['independent_literal_conditional_final_neighbors'])==(98,256,128,64768)
guards=[check_guard(t) for t in ('E236_normalized_unknown_key_v1','E236_independent_normalized_unknown_key_v1')]
assert s['joint_paired_key_gate'] is False
table='\n'.join(f"| {r['language']} | {r['kind']} | {r['rate']} | {r['old_edit_errors']} → {r['edit_errors']} | {100*r['CER']:.6f}% | {r['exact_requests']} | {r['correct_natural_model_requests'] if r['kind']=='natural' else 'undefined'} | {r['improved_requests']} / {r['regressed_requests']} |" for r in ss)
gate_table='\n'.join(f"| {k} | {'PASS' if value else 'FAIL'} |" for k,value in s['gates'].items())
natural=[r for r in rr if(r['kind'],r['rate'])==('natural','0.03')]
key_table='\n'.join(f"| {r['language']} | {r['replicate']} | {r['selected_model']} | {r['old_edit_errors']} → {r['edit_errors']} | {100*r['truth_observed_key_agreement']:.2f}% | {100*r['possible_basis_key_agreement']:.2f}% |" for r in natural)
matching=[r for r in mr if(r['kind'],r['rate'],r['arm'])==('natural','0.03','MATCHING')];cert=Counter(r['objective_certificate'] for r in matching);assert cert=={'key_objective_tie':5,'truth_key_above_selected':3}
assert all(r['full_improving_neighbors']==0 for r in full)
p=Path('reports/E236_NORMALIZED_UNKNOWN_KEY_REPORT.md');assert not p.exists()
p.write_text(f'''# E236 — Normalization fixes Latin practice recovery but leaves English key search failing

2026-10-04. Independent mathematical audit passes; the registered paired hidden-key gate **FAILS**. Latin natural boundary-loss requests become exact, but English aggregate errors regress. Successful supplied-key parsing does not guarantee successful key search.

## Fixed question and intervention

We divide every frozen character-context factor by23 and change nothing else from E233: all32requests, original cipher streams, modern family/book shape, two candidate profiles, three random starts and rate-specific frequency starts, four key replicas, and100conditional-swap cap remain fixed. The solver still receives only opaque ID, relabeled book, four streams and channel rate; it does not receive true length, plaintext, key or language label. This is algorithmic interface withholding, not OS/template secrecy.

All128zero-loss trials and complete selections reproduce E233 exactly after scaling scores by23^-480 and per-message masses by23^-120. Every same-rate model start list remains unchanged. At boundary loss, different-length candidate readings receive different scaling, changing both parsing and the key-search landscape.

## Recovery, including regressions

Each row represents four dependent key replicas of the same480-character passage group, not1,920independent source characters. Edit distance is summed separately across messages. Earlier aligned-letter agreement measures are not substituted for this CER.

| Source | Kind | Loss | Old → new edits /1,920 | New CER | Exact requests /4 | Correct natural profile /4 | Improved / regressed requests |
|---|---|---:|---:|---:|---:|---:|---:|
{table}

Latin natural loss improves **16→0edits**, allfourpooledrequests/16individual-message evaluations exact. All21basis assignments possible on complete parses are recovered; two unreachable symbols retain two indistinguishable key completions.

English natural loss worsens **1,169→1,241edits (60.885417%→64.635417%)**. Two requests improve and two regress; no pooled request is exact, and onlyoneof four selects English, previouslytwo. Pooled natural errors worsen1,185→1,241, a regression of56edits; this fails the strict-improvement gate as well as the English no-worse gate.

| Source | Key replica | Selected profile | Old → new edits /480 | Observed-truth key agreement | Possible-parse key agreement |
|---|---:|---|---:|---:|---:|
{key_table}

The English replica with all20truth-observed labels correct retains **two reading edits** and21/23possible-parse assignments correct. The remaining labels can occur in alternative parses; they are not declared irrelevant. Its residual errors are consistent with E235's supplied-key wrong-length floor. E242 removes that floor only by additionally supplying true length. Three English matching endpoints still score strictly below their true key's full best-path score. Matching natural certificates remain five ties and three true-key-above-selected cases.

Every shuffled request still chooses Latin, with no rejection decision, despite roughly78–80%CER at loss. Improvements on these invertible random-text controls do not establish semantic discrimination.

## Registered gates and search limits

| Frozen gate | Result |
|---|---|
{gate_table}

All256trials reach their conditional stop. That checks the selected reading's key swaps, not every reparsed neighbor or a global optimum. For the two preselected first natural-loss matching endpoints, all253fully reparsed single swaps independently have zero improvements, with Latinone/Englishthreeequal-score neighbors. The English endpoint has405matching-model edits and a higher-scoring true key: it is still a full single-swap trap. Other restart full neighborhoods and global optimality remain unqualified.

## Verification and next decision

All **98fixtures**, **256qualified full search replays**, **{v['independent_literal_context_trajectory_points']:,} literal trajectory points**, **64,768conditional endpoint neighbors**, and **506independent renamed-book full neighbors** check exactly; **{s['conditional_proposals']:,}** conditional proposals. Sources, keys, starts, profile selection, metrics, gate predicates and prior sealed hashes remain exact. Large full lexical extrema are shared qualified replay, not a fresh independent large-lex proof.

Guarded primary {guards[0]['seconds']/60:.2f}min and audit {guards[1]['seconds']/60:.2f}min, no physical storage events. Original long primary's actual computing child was also observed by the qualified OP001companion; its launcher limitation remains documented. No new native/CAL/FINAL/source/public confirmation, GPU, Azure, reset, publication or researcher contact.

Normalization remains useful for removing the identified length reward and for supplied-key readings. It cannot be adopted as a successful hidden-key solution. E240's unchanged old-objective three-cycle diagnostic is independently auditing a larger neighborhood; it does not automatically qualify the normalized objective. E243 has prepared different sourcegroups without success-based selection. After those fixed checks, freeze broader known-key benchmarks and a separately qualified supplied-length key-search diagnostic. Length, modern family and alphabet remain oracle information; no historical language or mechanism is established.

## Plain-language explanation

**Question.** Does correcting a scoring bias let the decoder find the hidden key as well as read text with a supplied key?

**Approach.** We used the same encoded passages and starting guesses, changed one scoring factor, and independently checked the complete searches.

**Findings.** Latin passages became exact. English remained badly wrong overall and got slightly worse, although one correctly recovered key produced only two reading errors.

**Limitations.** A good reading rule can still get stuck while finding a key. We supplied a modern coding system and tested familiar passages, so this is no Voynich decipherment.

**Next step.** Check larger key changes, test different sourcegroups, and isolate the role of text length before considering manuscript application.

[Protocol](../experiments/E236_normalized_unknown_key_protocol_v1.md), [paired recovery](../results/E236/v1/recovery_rows.json), [model certificates](../results/E236/v1/model_rows.json), [audit](../results/E236/v1/validation.json).
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_sha256=sha(__file__),plain_language=True,joint_failure_and_English_regressions_preserved=True,key_reading_and_profile_separated=True,matching_certificates=dict(cert),no_native_or_global_claim=True))
paths=['tests/test_E236_normalized_key_helpers.py','logs/project_state_archives/PROJECT_STATE_pre_E236_running.md','logs/project_state_archives/ROADMAP_pre_E236_running.md']
n=seal('E236',p.as_posix(),'E236 normalized hidden-key jointFAIL:Latin natural loss16→0edits/all4requests exact;English1169→1241/1920edits,2improved/2regressed,1of4correctprofiles.98fixtures/256replays/4069literalpoints/64768conditional+506fullneighbors exact;true-key English floor2edits distinct from search traps.',paths,'paired normalized hidden-key failure with Latin success and English regressions; adaptive supplied-family practice only')
print(dict(status='sealed',paths=n))
