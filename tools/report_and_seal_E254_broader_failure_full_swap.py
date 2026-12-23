from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E254/v1');s=load(O/'summary.json');v=load(O/'validation.json');rows=load(O/'case_rows.json');amend=load('data/metadata/E254_mapping_audit_amendment_v2.json');assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E254_broader_failure_full_swap_v2.py') and (v['fixtures'],v['independent_literal_numeric_message_records'],v['independent_full_swap_scores'],v['qualified_independent_lexical_message_replays'])==(157,2040,506,24)
for p,h in amend['preserved'].items():assert sha(p)==h
g=[check_guard(t) for t in ('E254_broader_failure_full_swap_v1','E254_independent_broader_failure_full_swap_v2')];table='\n'.join(f"| {r['request_index']} | {r['rate']} | {r['baseline_metrics']['edit_errors']} /480 | {r['improving_full_swaps']} | {r['equal_full_swaps']} | {r['worsening_full_swaps']} | {r['chosen_metrics']['edit_errors']} /480 |" for r in rows);p=Path('reports/E254_BROADER_FAILURE_FULL_SWAP_REPORT.md');assert not p.exists();p.write_text(f'''# E254 — Broader failed endpoints are genuine full single-swap traps

2026-10-04. All correctness checks pass; all three diagnostic improvement predictions **FAIL**. The first E249failed English loss request and its zero-loss companion each have **zero improving fully reparsed single swaps** among253. Both true keys score strictly above the failed endpoint under the matching English profile. A better solution exists, but a single-swap neighborhood cannot escape these endpoints.

## Frozen diagnostic pair and scope

E249request0is the first nonexact natural3%loss request in original arrayorder; request5is its Englishreplica1zero-loss companion. The matching ENarms have367and358edits, distinct from E249's cross-profile selected LAreadings with411and415edits. This experiment uses the matching ENprofile as extra diagnostic knowledge. It does not choose between unknown historical languages.

Original book/streams, normalized E221trigrams dividedby23, loss rates, supplied120-letter message lengths and endpoint keys remain fixed. Every lexicographic swap of23target assignments is evaluated with each passage reparsed. There is no new start, climb, pruning, three-cycle or injected true-key move. The true key is separately evaluated as an audit diagnostic.

## Complete neighborhood

| Request | Loss | Matching-profile baseline edits | Improving swaps | Equal swaps | Worsening swaps | Chosen result edits |
|---:|---:|---:|---:|---:|---:|---:|
{table}

No strict improving move is selected; both baselines remain. The three equal-score swaps percase are retained. Equality is not a unique key or a full-global optimum. The old conditional stopping rule is also independently checked on all506swaps while holding base readings fixed, but full reparsing now strengthens the stop certificate for this exact single-swap neighborhood.

The positive hypotheses were an improving fullswap at eachendpoint and lower errors from both selectedmoves. Allfail. Preserve this distinction: the experiment successfully diagnoses a local trap while failing to improve recovery. Known true-key score dominance shows the trap is suboptimal for the matching profile; it does not prove the true key globally best or establish any larger-move path.

These are previously exposed practice passages from supplied modern tables, with known lengths and a known source profile. The two conditions share passages/key and are not independent semantic samples. No native manuscript likelihood or writing-family acceptance follows.

## Independent audit and correction history

All157overlapping fixtures pass. All510baseline/true-key/neighbor evaluations yield2040message records independently checked by literal substring/barrier forward calculation: paths, mass, best product, best-path count, selected-string mass/conditional mass and exact120length. All506fullscores,506fixed-reading conditionalswaps, keys, edit/key-agreement metrics, selection/ties/sourcebook reconstruction and original hashes agree.

Twenty-four message calls independently replay qualified length-conditioned lexical extrema for baseline,truekey and chosenresult in eachcase. Large lexical extrema for all other candidates retain the shared-kernel qualification limit; independent numeric checks cover every candidate. This is a supplied-length, matching-profile, full-single-swap certificate only: no three-cycle, global or historical claim.

The original audit stopped before baseline/candidate comparison on a source-schema TypeError. E223's plaintext_to_symbol is a list of integer target indices; version1incorrectly used characterdictionary indexing. Separately frozen version2corrects only reconstruction to letters[permutation[rank[character]]] and adds snapshot/selfhash checks. Originalprotocol/code/failurelog/guard and all primaryoutputs remain byte-for-byte preserved. No source, score, candidate, metric, prediction or gate changed, and no candidate outcomes were interpreted before correction. The failure was software bookkeeping; no physical storage event occurred.

Guarded primary{g[0]['seconds']:.2f}s/auditv2{g[1]['seconds']/60:.2f}min, prior seals/correction snapshots exact. No new corpus/native/CAL/FINAL, GPU, Azure, reset, contact or publication.

## Decision and next step

More iterations of this unchanged strictly improving single-swap rule cannot move from these fixed endpoints. A new initialization or larger neighborhood requires a separately frozen experiment; exact recovery still would concern only this supplied practice family. Avoid relying on E250's practically weak pruning result to justify a huge neighborhood.

Proceed with the native writing-gap counterfactual separately. E205/E251/E253syntax failures and E255source-guided image uncertainties remain; escaping a practice-key trap cannot resolve them. A later controlled multistart test can measure escape without selecting favorable passages or importing the true key into initialization.

## Plain-language explanation

**Question.** Did the failed search stop because it neglected to reconsider the reading after a key swap?

**Approach.** We tried every possible single swap and reread all four passages each time. Another calculation checked every score and result.

**Findings.** No single swap helped either failed case. We still know a better key exists because the true key reads the passages exactly and scores higher.

**Limitations.** This proves a local trap under this particular move set, not that all searches must fail. The cipher, lengths and source model are supplied practice information, not established Voynich facts.

**Next step.** Test a separately frozen escape strategy, while continuing to investigate the actual manuscript's writing rules.

[Protocol](../experiments/E254_broader_failure_full_swap_protocol_v1.md), [preserved correction](../experiments/E254_mapping_audit_amendment_v2.md), [case rows](../results/E254/v1/case_rows.json), [audit](../results/E254/v1/validation.json).
''',encoding='utf-8');dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_sha256=sha(__file__),plain_language=True,failed_predictions_and_failed_audit_preserved=True,no_global_historical_or_native_claim=True));n=seal('E254',p.as_posix(),'E254 fullswap diagnosis mathPASS/improvementFAIL:bothmatchingENfailedendpoints0improving/3equal/250worsening swaps,truekeybetter.157fixtures/506fullscores/2040literalnumericrecords/24qualifiedlexicalcalls exact. Originalfailedsource-list audit/primarybytes preserved; no global/nativeclaim.',[],'bounded full single-swap failure certificate with matching-profile and supplied-length oracle limitations');print(dict(status='sealed',paths=n))
