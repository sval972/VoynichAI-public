# E041 — Following terminal edits into the finished generator text

2026-09-22. Complete observation-only exact-output study. This is implementation evidence, not a manuscript decipherment.

## Plain-language explanation

**Question.** Our previous study found that the copying program puts m-ending words near line ends. Does its explicit ending-change rule actually create those words, or is some other part of the program responsible?

**Approach.** We added a separate observation log to the existing program. It records each proposed word reaching the line-fit stage, the ending edit, any further shortening, whether the word is printed, and where it ends up on the finished line. Four checks confirmed that adding the log did not change the previously saved output. We counted every recorded case, including rejected words.

**Finding.** About 95% of the m-ending words at line ends were directly created by this explicit ending rule in the two runs. None of the m-ending words inside lines received this direct edit at the moment they were printed. Those interior words may still be copies or descendants of earlier edited words; this log does not follow their full history.

**Why it matters.** The resemblance is substantially programmed in. We should not mistake this output pattern for independent evidence that the manuscript was produced by copying, nor for proof that its r and m signs are versions of one letter. At the same time, this provides a concrete competing explanation worth testing against the language interpretation.

**Limitations and next step.** Watching the program explains the immediate path of these particular words. It does not tell us what would happen if the rule were removed, because later copying and random decisions could change too. The next bounded experiment will change the rule deliberately and compare whole resulting texts under fixed settings. It will still be a test of a program, not a translation of Voynich.

## Frozen question and integrity gates

[Protocol](../experiments/E041_terminal_trace_protocol_v1.md), [registration](../data/metadata/E041_preregistration.json), run manifest, analysis, verification.

Copied the previously restricted E026 primary build into a new project-local tree. Eleven added lines in SelfCitationTextGenerator introduce observation-only identifiers and logging calls. Removing those marked lines reconstructs the original E026 file exactly; the other 29 existing Java source files are byte-identical. A new helper writes a capped sidecar; it does not access random generators or change proposal/group objects, equality, hash or collection iteration. Existing E026 data restrictions and adaptations remain in force.

Ran traced seeds 19 and 55, an independent traced repeat of 19, and a trace-disabled 19. All four raw output hashes and generated-only hashes match E026. The repeated trace is byte-identical; the disabled run creates no trace file. Trace events concern only candidates reaching the outer accepted-proposal-list loop, not every earlier source selection or morpher rejection. Candidate IDs are explicit event identities, never guessed from equal spellings.

## Primary registered prediction

The new source-informed prediction was that more than half of actual last-word m endings on lines of at least three words would have a directly observed changed lookup to an m-ending token, surviving further trimming and acceptance. Both seeds pass. This is adaptive implementation research on two previously studied deterministic trajectories, not independent manuscript confirmation.

| Seed | Last-word m endings with direct surviving m lookup | Nonlast m endings with direct surviving m lookup | Trim attempts, all lines | Rejected fit candidates, all lines |
|---|---:|---:|---:|---:|
| 19 | 359/379 (94.72%) | 0/327 | 2,221 | 1,490 |
| 55 | 420/439 (95.67%) | 0/323 | 2,290 | 1,513 |

The primary panels contain the same 10,801 and 10,452 emitted words as E040. The remaining 20 and 19 last-word m endings have no direct m lookup at this emission. Including every generated line yields 361/382 and 421/441 directly edited last-word m endings; nonlast direct counts remain zero out of 327 and 323. No emitted m falls in the registered category of an observed m lookup that failed to survive before an m ending reappeared.

“No direct lookup” is not “no causal influence.” A word can be copied from an earlier edited word, or produced by other morphological routes; full ancestral linkage was deliberately excluded. Similarly, absence of a nonfinal direct edit in these runs does not prove the implementation can never emit one.

## All changed lookup paths, including rejected proposals

The following counts use all generated lines. Every changed mapped token survives the further shortening stage in these runs, but many resulting candidate words still fail to fit. Accepted mapped candidates all occupy the final word position in their actual emitted line.

| Lookup | Seed 19 attempted / accepted | Seed 55 attempted / accepted |
|---|---:|---:|
| al → am | 262 / 73 | 229 / 63 |
| ar → am | 296 / 94 | 315 / 90 |
| ol → om | 337 / 76 | 290 / 96 |
| or → om | 161 / 49 | 261 / 77 |
| iin → im | 183 / 58 | 258 / 86 |
| iiin → im | 22 / 11 | 26 / 9 |
| am → ag | 66 / 17 | 48 / 9 |
| om → og | 39 / 8 | 68 / 18 |
| im → mg | 19 / 3 | 35 / 11 |
| in → n | 125 / 67 | 150 / 83 |

The complete result also retains unchanged lookup pairs, not just this selected changed-map table. Seed 19 records 12,313 fit candidates, 2,221 trims, 1,510 changed lookups and 10,823 emitted words. Seed 55 records 11,981 candidates, 2,290 trims, 1,680 changed lookups and 10,468 emitted words. Neither candidate count nor trim count should be substituted for final-word frequency.

## Layout behavior and inference limits

There are 257/263 exact-fit trim triggers. The existing pre-separator fit check causes 605/627 generated lines to finish one character over their chosen budget. No observed line exceeds its budget by more than one. These budgets are Java spelling-string lengths, not measured manuscript widths. This is a property of the preserved implementation; we did not fix it during observation.

**Observation:** immediate terminal lookups create most line-final m endings in these artifacts, with exact output equivalence. **Inference:** the generator's broad m preference is heavily supported by explicit layout-conditioned substitutions. **Unresolved:** whole-system dependence on those rules, copying ancestry of nonfinal m, detailed compatibility with native data, and historical plausibility.

There is no new native corpus calculation, held-out test, historical-language comparison or H010/H011 evidence. The two generator seeds are not independent manuscripts. Direct-event attribution is not an intervention, an estimate of a no-rule output, or a measure of the manuscript's causal mechanism. H009 common-letter identity remains open. The previously deferred E029 prefix question stays separate.

## Verification, resources and next step

Independent verification reconstructed 24,294 complete candidate records and all 2,398 emitted lines from 86,700 primary trace events. It checks lookup tables against E039, snapshots, acceptance, original output hashes, every aggregate and E040 m-count accounting. Seven scientific tests pass for event linkage, proposal multiplicity, rejection, continued writing, overshoot, short-line filtering and tampering. All 793 prior unique hashes remain intact.

Compilation took 11.35 seconds; each of the four generation processes took 0.74–0.86 seconds. Primary trace sizes are approximately 1.09 and 1.08 MB; all core artifacts were about 5.2 MB at verification, below the frozen limits. No execution/equivalence failure or protocol repair occurred. Source review checked Java escape bytes before compilation without changing the prepared source. An initial attempt to read a guessed prior tool filename failed; the correct file was then located with the file inventory. No research outcome depended on that read failure.

All source, temporary files, traces and outputs remain inside VoynichAI. No active process, GPU, Azure or external publication. Continue with [E042 controlled terminal-rule intervention design](../experiments/E042_design_brief.md), freezing its protocol before altered-output results.
