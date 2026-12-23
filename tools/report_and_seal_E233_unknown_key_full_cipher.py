from pathlib import Path
from collections import Counter
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E233/v1');s=load(O/'summary.json');v=load(O/'validation.json');ss=load(O/'strata.json');rr=load(O/'recovery_rows.json');mr=load(O/'model_rows.json');full=load(O/'full_neighbor_diagnostics.json')
assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E233_unknown_key_full_cipher.py')
assert (v['fixtures'],s['restarts'],s['zero_E226_baseline_trials'],v['independent_literal_conditional_final_neighbors'])==(78,256,128,64768)
guards=[check_guard(t) for t in ('E233_unknown_key_full_cipher_v1','E233_independent_unknown_key_full_cipher_v1')]
table='\n'.join('| '+r['language']+' | '+r['kind']+' | '+r['rate']+' | '+str(r['edit_errors'])+' | '+f"{100*r['CER']:.6f}%"+' | '+str(r['exact_requests'])+' | '+str(r['correct_natural_model_requests'] if r['kind']=='natural' else 'not defined')+' |' for r in ss)
cert=Counter(r['objective_certificate'] for r in mr if(r['kind'],r['rate'],r['arm'])==('natural','0.03','MATCHING'));assert cert=={'key_objective_tie':5,'truth_key_above_selected':3}
p=Path('reports/E233_UNKNOWN_KEY_AND_GROUPING_REPORT.md');assert not p.exists()
p.write_text(f'''# E233 — Hidden key and uncertain component grouping on unchanged cipher outputs

2026-10-04. Mathematical audit passes. Registered joint recovery gate **FAILS**: English natural-text recovery exceeds the error limit, neither language has an exact four-message request at boundary loss, and two English requests choose the other profile. All earlier outcomes remain preserved.

## Question and frozen setup

Can the qualified search recover a hidden key and uncertain letter grouping at once? We used the same four 120-character messages per language and text kind, four previous shared-key permutations, and unchanged original v2 cipher outputs at zero or 3% missing boundaries. The solver receives only an opaque request ID, relabeled component book, four cipher-token streams and channel rate. It does not receive the source label, key, plaintext or grouping. The modern practice family, alphabet, book shape and channel remain supplied.

Both frozen EN/LA models use the same three earlier random starts plus their own first-stream uniform-channel frequency start, with a 100-swap cap. This is an algorithmic interface, not human/OS secrecy: comparing the supplied book with the public original template could reveal its relabeling, but that method is not used. It is not a historical cipher-family test.

## Recovery results

Each row evaluates four dependent key replicas of the same 480-character passage group: 1,920 character evaluations, not 1,920 independent source characters. Edit distance is calculated separately in each message and then summed; it differs from earlier aligned-letter agreement metrics.

| Source profile | Text kind | Boundary-loss rate | Edits / 1,920 evaluated characters | CER | Exact four-message requests / 4 | Correct natural profile / 4 |
|---|---|---:|---:|---:|---:|---:|
{table}

All eight natural zero-loss requests are exact and choose the correct profile. Every one of the **128 zero-loss model trials**, key/swap/ratio trajectories and endpoint/model selections reproduces E226 with the channel constant factored out.

At 3% loss, Latin has **16/1,920 edits (0.833333%)**, zero exact pooled requests and 12/16 exact individual-message evaluations. English has **1,169/1,920 edits (60.885417%)**, zero exact pooled requests and 2/16 exact individual-message evaluations. Only two English requests choose English; the others choose Latin. The solver also supplies confident closed-set winners for every shuffled request, all Latin, with no tie. It has no semantic rejection mechanism.

## Separating key errors from reading errors

Every Latin loss request recovers all **21 basis labels that can occur on a complete parse**. The other two are unreachable and have two indistinguishable key completions. Its residual four edits per request therefore remain even with the recovered relevant key: the registered artificial score prefers a wrong reading.

One English loss request recovers all 20 labels observed in its true text, but only 20/23 labels possible across all alternative parses. The remaining three are not safely called irrelevant or factorially interchangeable. Its residual four edits match the known-key reading limitation. The other three matching English endpoints score strictly below the true key's best-path objective and retain large key errors. Across matching natural-loss models, there are **five key-objective ties and three true-key-above-selected certificates**.

The two fixed full-neighbor diagnostics examine all 253 key swaps for the first Latin and English natural-loss matching endpoints. Both have **zero improving full neighbors**, with one and three equal-score neighbors respectively. The English endpoint still has 327 edits, and the true key scores higher: a full single-swap local optimum can be far from the correct key. The other 254 restart endpoints' full neighborhoods and global optimality remain unqualified. A true key's best reading is not automatically the literal truth under this score.

Twenty-two of the 32 model-specific frequency starts at 3% loss differ from their zero-loss versions. Rate comparisons therefore include an initialization change and do not isolate grouping alone. A paired score intervention must keep the starts fixed at each rate.

## Independent verification and scope

All **78 fixtures**, **256 full search replays**, **{v['independent_literal_context_trajectory_points']:,} independent literal trajectory points**, **64,768 fixed-reading endpoint neighbors** and **506 independently renamed-book full neighbors** check exactly. There are **{s['conditional_proposals']:,} conditional proposals** in the registered searches. Every trial reaches its specified conditional stop. Replay shares qualified graph/search kernels; independent full large lexical extrema and full/global convergence are not established.

Guarded primary {guards[0]['seconds']/60:.2f}min and audit {guards[1]['seconds']/60:.2f}min; no new physical storage errors. Source versions, old trials and exposure roles remain exact. Scores omit finite-deck/code-choice/rejection likelihood and a calibrated variable-length prior. The practice passages have been repeatedly used adaptively. No native, CAL or FINAL text, GPU, Azure, reset, new source, publication or researcher contact entered the experiment.

## Next step

Register the E236 paired normalization test with exactly the same requests and starts. E235 shows that removing the per-letter factor improves supplied-key readings, while its failed discrimination gate and regression remain. If hidden-key traps persist, qualify a search that can change several assignments jointly or a partial-key bound before spending on wider searches. LR015 supplies prior art; a stronger search still cannot turn an inadequate objective into a translation.

## Plain-language explanation

**Question.** Can we find the key when some boundaries between encoded letters have also disappeared?

**Approach.** We encrypted known practice passages, hid their keys and language labels, and kept the search settings fixed. An independent audit replayed the calculations.

**Findings.** With intact boundaries, all natural-text cases were recovered. With missing boundaries, Latin keys were recovered but a few letters were still misread. Three English searches became trapped far from the correct key, and two chose the wrong language model.

**Limitations.** A stopped search can still be wrong, and a correct key can still produce a wrong reading under our score. We supplied a modern coding family; this does not establish Voynich's language or mechanism.

**Next step.** Test the scoring correction with the key hidden, keeping the same starting guesses, then address any remaining search traps separately.

[Protocol](../experiments/E233_unknown_key_full_cipher_protocol_v1.md), [results](../results/E233/v1/recovery_rows.json), [certificates](../results/E233/v1/model_rows.json), [full-neighbor diagnostics](../results/E233/v1/full_neighbor_diagnostics.json).
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_sha256=sha(__file__),plain_language=True,matching_natural_loss_key_certificates=dict(cert),joint_failure_preserved=True,no_native_or_global_claim=True))
note='E233 unknown-key/grouping jointFAIL: natural loss LA16/1920edits=0.833333%, EN1169/1920=60.885417%;0exact pooled each/6of8correct profiles. All128zero trials/E226selection exact,78fixtures/256replays/3608literal points/64768conditional+506full neighbors verified;twofull-local diagnostic stops stillnotglobal. No native claim.'
paths=['logs/project_state_archives/PROJECT_STATE_pre_E233_running.md','logs/project_state_archives/ROADMAP_pre_E233_running.md']
n=seal('E233',p.as_posix(),note,paths,'hidden key/grouping controlled benchmark failure; correct-key reading errors separated from global-search traps; modern supplied family')
print(dict(status='sealed',paths=n))
