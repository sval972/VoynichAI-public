from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E243/v1');s=load(O/'summary.json');v=load(O/'validation_v2.json');inventory=load(O/'candidate_groups.json')
assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E243_group_aware_batch_v2.py') and (v['fixtures'],v['all_original_message_rows_checked'],v['all_selected_cases_checked'])==(27,94,32)
guards=[check_guard(t) for t in ('E243_group_aware_batch_v1','E243_independent_group_aware_batch_v2')]
failed=load('logs/storage_resume_2026_10_03/E243_independent_group_aware_batch_v1_guard.json');assert failed['worker_returncode']==1 and not failed['storage_events'] and failed['stop_reason'] is None
amend=load('data/metadata/E243_verifier_schema_amendment_v2.json')
for p,h in amend['original_files'].items():assert sha(p)==h
table='\n'.join(f"| {r['language']} | {', '.join(r['excluded_previous_groups'])} | {', '.join(r['selected_groups'])} | {len(r['available_groups'])} |" for r in inventory)
p=Path('reports/E243_GROUP_AWARE_BATCH_REPORT.md');assert not p.exists()
p.write_text(f'''# E243 — A broader practice batch selected without decoder outcomes

2026-10-04. All five source-preservation/readiness gates pass after an independently audited verifier-only schema correction. The prepared batch contains eight natural messages from eight different sourcegroups, eight paired shuffles, and 32 unchanged original rate configurations. No decoder was run in this experiment.

## Selection and evidence

We excluded every book or herbal entry that supplied an earlier E228 quartet message. Within each remaining permitted group, we selected the first natural message in original source-array order. Groups were ranked by a frozen hash of language and group identifier, without inspecting recovery scores. Each message retains its complete original fields, 120-character target, paired shuffle, and original zero/3% boundary-loss cipher streams.

| Profile | Earlier groups excluded | Selected groups | Remaining eligible groups |
|---|---|---|---:|
{table}

Latin groups are books within one sourcework; English groups are entries within another sourcework. They are not eight independent sourceworks. All messages were previously exposed adaptive development material. The selection offers broader coverage within those sources, not fresh heldout confirmation.

The independent audit reconstructed the selection from all **94 original rows**, checked all **32 selected cases**, reproduced source-unit indexing/hashes and original tokens, and independently checked literal truth support using recursive substring/prefix reachability. All **27 fixtures** pass. All original outputs, source roles and earlier sealed hashes remain exact. Guarded primary {guards[0]['seconds']:.2f}s; successful audit {guards[1]['seconds']:.2f}s; no physical storage errors.

## Preserved verifier failure

The first independent verifier assumed paired natural and shuffled records differed only in text and kind. Some original shuffled records also retain `natural_truth_sha256`, a checksum linking to their natural target. That verifier stopped on its extra-field assertion before scoring readiness. Its original code, log and failed guard remain preserved.

A separately frozen correction checks the original identity fields and character multisets, rejects unknown fields, and verifies every optional shuffled checksum. It does not alter the production selector, source payload, cipher streams, readiness gates or original outputs. Seven added schema/corruption fixtures check this correction; all original files were snapshotted before and verified after the full reaudit. This is a verifier repair, not a rescued recovery result.

## Limits and next step

No reading accuracy, language identification or historical-family claim follows from readiness. We used no new source, paragraph parsing, normalization, re-encryption, native/CAL/FINAL text, public-example confirmation, GPU, Azure, reset, publication or researcher contact.

Finish E236/E240's fixed audits before freezing E244's benchmark strategy. Then compare known-key unrestricted and supplied-length parsing on these different groups. This will test whether the old passage-specific error diagnosis persists; true length remains extra supplied information. Hidden-key success must be evaluated separately, and no successful modern practice result can establish the manuscript's mechanism.

## Plain-language explanation

**Question.** Have we been testing the decoder on too few familiar passages?

**Approach.** We prepared passages from different books and herbal entries, choosing them by a rule that cannot favor successful decoding. We retained the earlier encoded copies and checked their provenance independently.

**Findings.** A complete broader batch is ready. We repaired an audit assumption about a checksum and preserved that failure.

**Limitations.** This is preparation, not successful decoding. These passages come from two sources we have already used; they are not unseen Voynich text.

**Next step.** Test the frozen decoder on this batch and report failures as carefully as successes.

[Protocol](../experiments/E243_group_aware_batch_protocol_v1.md), [correction](../experiments/E243_verifier_schema_amendment_v2.md), [case inventory](../results/E243/v1/cases.json), [independent audit](../results/E243/v1/validation_v2.json).
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_sha256=sha(__file__),plain_language=True,original_verifier_failure_preserved=True,no_recovery_or_heldout_claim=True))
n=seal('E243',p.as_posix(),'E243 broader adaptive batch READY:8different sourcegroups/8natural+8pairedshuffled messages/32originalrate cases;27fixtures/94oldrows/32independent support checks exact. Original verifier extra-checksum failure and frozen correction preserved; no recovery or fresh-heldout claim.',['tests/test_E243_group_batch_helpers.py','tests/test_E243_pair_schema_audit.py'],'source-preserving group-aware practice preparation; no recovery/native/heldout claim')
print(dict(status='sealed',paths=n))
