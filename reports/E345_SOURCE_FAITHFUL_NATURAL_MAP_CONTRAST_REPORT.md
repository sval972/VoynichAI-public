# E345: conditional MAP on fixed ordinary-language folds

The independent arithmetic audit passes; the five registered scientific gates jointly **PASS**. The practical pool-benefit bound is True. This tests an improved fitting operator on previously exposed Latin/English development folds, not manuscript copying, absence of natural-language editing, or a translation. [Protocol](../experiments/E345_source_faithful_natural_MAP_contrast_protocol.md); [audit](../results/E345/v1/validation.json); all aggregates.

## Fixed data and fitting

Identical original E339 fitting/evaluation references, source groups, whitespace boundaries and quotas are retained. Four leave-group-out folds per source evaluate128pairs each,1,024total. Training uses up to256 original pairs from each other group; short groups stay short. These source FIT passages and folds are already exposed, with crossfold overlap; they are not independent populations or fresh heldout confirmation. No raw source is reparsed, no protected/native text or image opened, and no source, seed or language selected by scores.

All11complete-word proper densities are scored. RAW/ENDING use unchanged backoff/strength20. HEURISTIC retains minimum-alignment fitting; standalone MAP and mixture MAP initialize from it and make exactly16 updates with fixed priors1/2 and1/10. The latter fits the actual quarter-edit/three-quarter-fixedENDING law with posterior responsibilities once per word. Background, quotas, weights, representation, common fallback and parent-frequency pool stay fixed. No held-group parameter fit, restart, best iteration or global-optimum claim. Rational projection produces exact final evaluation rows but does not make numerical learning exact.

POOL conditions on parent length/last letter and averages fitting parent occurrences, including actual parents where present. Every target remains; unsupported strata give LOCAL=POOL=ENDING. Ordinary language may itself have copying, morphology, syntax or thematic dependence, so this is a natural contrast, not known causal noncopying truth. Gains are descriptive practical margins, not population significance or calibrated refusal tests.

## Qualification and preserved implementation failures

Before natural fitting, the general26-letter audit passes72 posterior/projection cases,18histories/288updates and8scientific fixtures. Exact recursive labelled-path enumeration covers498 paths;80-digit arithmetic checks all action/emission counts, STOP positions, consumed input and objectives.26,640 scalar comparisons agree, maximum mixed absolute error7.105e-15. Six tolerated negative numerical objective changes are retained within the unchanged floating-point guard, not asserted exactly monotonic.

The initial registration preflight expected a different old audit status label; it stopped before registration or mathematics and is documented. The first independent qualification audit stops because JSON position keys are strings while reference positions are integers. Its source, saved outputs, traceback and nonzero no-storage-fault guard remain; separately frozenv2converts only verified STOP-position keys, with no tolerance/model change. Static review before natural prediction freezing also identifies tuple/list archive mismatch in the unexecuted natural auditor; separately frozenv3uses the qualified archival encoder for exact snapshot equality. Original auditor remains unchanged; newv2auditor is bound separately. These are archival comparison repairs, not rescues of scientific outcomes. [v2 amendment](../experiments/E345_archive_audit_amendment_v2.md); [v3 amendment](../experiments/E345_natural_snapshot_amendment_v3.md).

## Results: complete arms and groups

Lower losses are better, bits per complete target word. Pooled and equal-group means coincide here because every evaluation fold has128pairs; these are the same observations, not two confirmations.

| Density | Latin pooled | English pooled |
|---|---:|---:|
| RAW | 20.987304 | 15.937205 |
| ENDING | 21.104345 | 15.970570 |
| HEURISTIC_EDIT | 29.091706 | 23.171520 |
| HEURISTIC_LOCAL | 21.426506 | 16.186393 |
| HEURISTIC_POOL | 21.416410 | 16.182444 |
| STANDALONE_MAP_EDIT | 27.262224 | 21.821165 |
| STANDALONE_MAP_LOCAL | 21.383814 | 16.153746 |
| STANDALONE_MAP_POOL | 21.383710 | 16.153578 |
| MIXTURE_MAP_EDIT | 35.689834 | 31.580788 |
| MIXTURE_MAP_LOCAL | 21.408262 | 16.271244 |
| MIXTURE_MAP_POOL | 21.407643 | 16.271752 |

Positive gain means LOCAL predicts better than the named comparison. Only the frozen MIXTURE_MAP pool bound is a scientific contrast gate; all three arms are retained without selection.

| Source | Weighting | Estimator | LOCAL over ENDING | LOCAL over POOL | MAP over HEURISTIC LOCAL |
|---|---|---|---:|---:|---:|
| LA | POOLED | HEURISTIC | -0.322160 | -0.010096 | — |
| LA | POOLED | STANDALONE_MAP | -0.279469 | -0.000105 | — |
| LA | POOLED | MIXTURE_MAP | -0.303917 | -0.000619 | +0.018244 |
| LA | EQUAL_GROUP | HEURISTIC | -0.322160 | -0.010096 | — |
| LA | EQUAL_GROUP | STANDALONE_MAP | -0.279469 | -0.000105 | — |
| LA | EQUAL_GROUP | MIXTURE_MAP | -0.303917 | -0.000619 | +0.018244 |
| EN | POOLED | HEURISTIC | -0.215823 | -0.003949 | — |
| EN | POOLED | STANDALONE_MAP | -0.183176 | -0.000167 | — |
| EN | POOLED | MIXTURE_MAP | -0.300674 | +0.000508 | -0.084851 |
| EN | EQUAL_GROUP | HEURISTIC | -0.215823 | -0.003949 | — |
| EN | EQUAL_GROUP | STANDALONE_MAP | -0.183176 | -0.000167 | — |
| EN | EQUAL_GROUP | MIXTURE_MAP | -0.300674 | +0.000508 | -0.084851 |

| Source | Group | Fit pairs | Supported/eval | Known/novel/fallback | HEUR END/POOL | Standalone MAP END/POOL | Mixture MAP END/POOL |
|---|---|---:|---:|---:|---:|---:|---:|
| LA | 14 | 768 | 123/128 | 57/66/5 | -0.358543/-0.019412 | -0.342036/-0.000184 | -0.277246/-0.001028 |
| LA | 28 | 768 | 126/128 | 54/72/2 | -0.349079/-0.027305 | -0.306368/-0.000629 | -0.340190/+0.000830 |
| LA | 30 | 768 | 119/128 | 55/64/9 | -0.288356/-0.011573 | -0.190429/-0.000440 | -0.268648/-0.004904 |
| LA | 23 | 768 | 127/128 | 56/71/1 | -0.292664/+0.017906 | -0.279042/+0.000835 | -0.329582/+0.002625 |
| EN | entry:230 | 702 | 122/128 | 84/38/6 | -0.115516/-0.024038 | -0.035683/-0.001232 | -0.272009/+0.002422 |
| EN | entry:304 | 768 | 124/128 | 93/31/4 | -0.300017/-0.007386 | -0.274037/-0.000254 | -0.334374/+0.000118 |
| EN | entry:134 | 702 | 126/128 | 98/28/2 | -0.220496/+0.007430 | -0.220148/+0.000604 | -0.252547/+0.001340 |
| EN | entry:090 | 702 | 122/128 | 90/32/6 | -0.227264/+0.008197 | -0.202836/+0.000213 | -0.343767/-0.001847 |

All support counts and perpair references remain in the sealed archive. Native data has not entered these statistics. The four comparisons share a practical0.05margin with near-margin abstention1e-8, not four independent tests. Every group, weak/negative arm, fallback and original reference is kept.

## Independent checks, inference and next step

The independent checker verifies all8models/16MAPfits/256updates in80-digit ordinary probability arithmetic, with disclosed shared forward/backward mathematics and independent code. It reconstructs exact original selection from only bounded E339 archive prefixes, checks snapshots and duplicate ordering, verifies final projected rows and all11,264densities with separate backwards rational sums, and matches all5,120old E339 density values exactly. It recomputes every bit score and fixed aggregate. 27,584 numerical comparisons pass, maximum mixed absolute difference1.819e-12. Natural tolerated negative objective changes: 0.

Producer 152.697s / peak40.61MiB; audit mathematics366.113s / total411.413s including37,734 prior bindings. Successful guards and original failed audit guard are all closed, with no physical faults. No GPU/Azure/download/publication/contact/reset.

The fitting-control result E344 remains specific to supplied artificial mechanisms. These natural comparisons inform interpretation before native use; no outcome retrospectively rescues E339/E340. A separate estimator comparison on exactly the original E340 exposed TRAIN pairs must recheck exposure/readiness and be registered before scores. A positive native gain would still not identify copying, sounds or meaning. Independent physical/semantic constraints remain necessary. [Current consultation-status addendum](../literature/notes/research_map_status_2026_10_08.md) preserves earlier review editions and distinguishes access from replication.

## Plain-language explanation

**Question.** Does the new learning method find the same kind of neighbor-word benefit in ordinary Latin and English?

**Approach.** Keep the earlier ordinary-language examples and word boundaries fixed. Learn from other passages, compare predictions on the omitted passage, and independently check the arithmetic.

**Findings.** The extra benefit from the actual preceding word stays below the fixed practical margin in both ordinary-language sources. The edit-mixture model still predicts worse than the simpler ending-based baseline in both sources. The tables show every old and new fitter, including poor results.

**Limitations.** These passages were used earlier in the project. Ordinary language also contains repetition and relationships between nearby words; a good prediction does not reveal the cause or translate the manuscript.

**Next step.** Assess a separately registered comparison on the original manuscript training pairs, while seeking independent clues about the physical writing and meaning.
