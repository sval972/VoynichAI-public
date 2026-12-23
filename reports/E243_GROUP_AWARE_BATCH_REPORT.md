# E243 — A broader practice batch selected without decoder outcomes

2026-10-04. All five source-preservation/readiness gates pass after an independently audited verifier-only schema correction. The prepared batch contains eight natural messages from eight different sourcegroups, eight paired shuffles, and 32 unchanged original rate configurations. No decoder was run in this experiment.

## Selection and evidence

We excluded every book or herbal entry that supplied an earlier E228 quartet message. Within each remaining permitted group, we selected the first natural message in original source-array order. Groups were ranked by a frozen hash of language and group identifier, without inspecting recovery scores. Each message retains its complete original fields, 120-character target, paired shuffle, and original zero/3% boundary-loss cipher streams.

| Profile | Earlier groups excluded | Selected groups | Remaining eligible groups |
|---|---|---|---:|
| LA | 18, 4 | 22, 35, 33, 29 | 4 |
| EN | entry:044, entry:061 | entry:201, entry:097, entry:184, entry:076 | 10 |

Latin groups are books within one sourcework; English groups are entries within another sourcework. They are not eight independent sourceworks. All messages were previously exposed adaptive development material. The selection offers broader coverage within those sources, not fresh heldout confirmation.

The independent audit reconstructed the selection from all **94 original rows**, checked all **32 selected cases**, reproduced source-unit indexing/hashes and original tokens, and independently checked literal truth support using recursive substring/prefix reachability. All **27 fixtures** pass. All original outputs, source roles and earlier sealed hashes remain exact. Guarded primary 14.55s; successful audit 35.01s; no physical storage errors.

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

[Protocol](../experiments/E243_group_aware_batch_protocol_v1.md), [correction](../experiments/E243_verifier_schema_amendment_v2.md), case inventory, independent audit.
