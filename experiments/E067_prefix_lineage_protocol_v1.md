# E067 - Observation-only special-prefix lineage, v1

Frozen 2026-09-24 before new trace outcomes. Executes deferred E029 design question under chronological ID E067.

## Question and limits

How many special q proposals triggered by previousGroup.endsWithDyToken() actually produce primary/secondary emitted descendants in the pinned copying generator? E028 measured162/103 special proposals for seeds19/55 but did not link them to final output. A trace is descriptive program provenance, not an ablation or evidence of the manuscript's historical production. No statistical generalization from two seeds, native holdout, new generator settings or source/transcription changes.

## Frozen source and controls

Copy immutable data/processed/E026/v1/primary/src and license. Use E026 seed19/55 configs and pinned Java8 binary hashes, same runtime flags as E041. Add marked observation lines only in SelfCitationTextGenerator.java and SlimGroupMorpher.java; stripping those lines must reconstruct exact original bytes. A separate helper owns scalar IDs and append-only trace state. No changes to GlyphGroup fields, equality, hashing, collections used by generation, iteration ordering, random calls or returned values. Helper logs existing values only. Trace-enabled seed19 and55; trace-enabled seed19 repeat; trace-disabled seed19. Require every raw/generated-only output SHA equal to E026, repeat trace equality and absence of disabled trace. Failure blocks scientific interpretation.

## IDs and event schema

L: generated line number, line budget and paragraph flags. S: monotonically numbered source iteration, source-use and forced-use flags, source words, previous word; logged after source eligibility/force decisions. B: new morphology call ID, source and previous word, bound to active S. C: every choosePrefix draw (call, j, previous-null/dy/other state, rand), identical E028 bins. P: new proposal ID, call, j, actual prefix, source word, source first token, previous state, last draw and special-branch predicate. Y: successful prefix return (proposal ID and resulting word), only at each actual return g in tryToAddPrefix. R: raw morphology output slots before empty-return check. H: output slots after handleGallows. F: final returned morphology slots after optional reuse, logged at generator call return. G: complete group-use gate and force flag. W: candidate slot before trimming, available space and emitted count. D: same slot after any trim. A/X: accepted or space-rejected slot, final word and position/space. E: final emitted line text and count. String-list snapshots preserve slot order, not object hashes.

Every event includes active line/iteration/call IDs as applicable. Prefix success returns through add_remove with one raw slot; assert exact P/Y/raw relationship from source, not coincidental surface equality. handleGallows modifies only slot0; reuse may append a secondary child derived from that slot without replacing it. Preserve raw/H/F snapshots and independently audit these source constraints. No recursive prefix call occurs inside gallows/reuse under this pinned code; verify event ordering. Later copies from already emitted text are outside this immediate-call lineage and must not be mislabeled traced ancestry.

## Exhaustive special-proposal outcomes

Special = j0, previous nonnull ending dy, draw<90, actual q. If source first token is neither o nor y, mark prefix-ineligible; a later different prefix is not its descendant. Otherwise require Y success and raw single-slot output. If F group gate rejects (use=false and force=false), mark group_rejected. Otherwise follow primary slot0 through W,D,A/X: primary_emitted or primary_space_rejected. Also record final morphology secondary slots, their separate acceptance and whether emitted descendant begins with q. Do not equate retaining q surface with necessity of the special rule. A secondary descendant may lose the prefix; a primary may be shortened. Record q presence and string changes without pretending these identify glyph-level ancestral persistence.

All special proposals must have exactly one primary terminal category and complete immediate slot disposition before a survival fraction is reported. Every accepted slot across all calls must reconstruct the final line and exact generated-only file. Reconcile all600 E028 draw bins, total prefix calls and special proposals, not only headline counts. Report source iteration/morphology counts, ordinary versus special proposal totals, eligibility, gate/space rejection, primary/secondary emissions and q-start retention separately for both seeds. No pooled independent-sample p-value.

## Tests and execution

Synthetic parser fixtures cover ineligible proposal followed by another successful prefix, accepted primary, group rejection, space rejection, postprocessing/trim prefix loss, secondary descendants, duplicate/missing IDs, incomplete lines and tampered draw/slot lineage. Independent verifier reconstructs special event chains and output from raw TSV using separate logic; audits source insertion reversibility, all process hashes and prior seals. Production parser cannot infer missing edges from text matches. Preserve any failed trace/compile/verification attempt without overwrite; corrected artifacts require new version where needed.

Local CPU expected under60seconds perprocess, timeout60seconds and heap256MB. Trace cap100MB and500,000 events perrun; total processed/results cap400MB. Save source/patch/manifest and subprocess status after each step. No GPU/Azure; no long unattended job required. Original seed line remains in raw output but generated-only analysis excludes it exactly as E026. No intervention until separately registered after lineage results.
