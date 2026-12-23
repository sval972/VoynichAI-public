# E067 design - Prefix proposal lineage (deferred E029 question)

## Plain-language explanation

A copying-and-editing program contains a rule that often proposes a q-like prefix after a word with a particular ending. Earlier work counted how often the rule was considered, but not whether those proposals survived into the finished text. Follow each proposal through the program, including later changes and rejections. This tests what a known generator actually does; it does not prove the manuscript was generated that way.

## Existing evidence and scope

Implement the preserved E029 design question under a new chronological experiment ID. E028 found162/103 special q proposals for seeds19/55; E041 showed how observation-only event tracing can preserve E026 outputs exactly. Use the same pinned source, config, Java runtime and two seeds; no extra RNG calls, model tuning, native holdout or generator intervention. Keep every old source/result immutable.

## Source-grounded lineage design to preregister

Assign observation-only generator iteration, morphology-call and prefix-proposal IDs. Record source eligibility/forced use, every choosePrefix draw and actual proposal, special-branch condition, source first token, and successful prefix return. Successful special proposals arise in add_remove with one raw return slot; track that slot through handleGallows and the final morphology return. The reuse helper may append a secondary descendant but does not replace the primary slot. Trace primary and secondary slots separately through the generator gate, optional trimming, acceptance/space rejection, and final emitted line.

Do not put IDs into GlyphGroup, equality, hashes or source-selection collections. Use separate scalar observation state and append-only logs; strip all marked inserted lines to reconstruct original source bytes. Never infer lineage merely from matching surface strings. A successful prefix proposal can have its q lost during later transformations yet retain a traced descendant. A rejected q proposal followed by another successful prefix does not cause the later word.

Require exact original output equality for both seeds, traced repeat equality and trace-disabled equality. Reconcile E028 draw bins/proposal counts. Reconstruct every emitted line from accepted slots. Every special proposal needs an explicit outcome: ineligible source prefix, later group rejection, primary space rejection, or primary emission; preserve any secondary descendant separately. If complete attribution is unsupported, report gaps rather than inventing survival percentages. A lineage association is not a counterfactual intervention effect. Register detailed event schema, tests, trace/time caps and interpretation before execution.

Use local bounded CPU runs and perprocess checkpoints; no GPU/Azure. This design is unexecuted at E066 completion.
