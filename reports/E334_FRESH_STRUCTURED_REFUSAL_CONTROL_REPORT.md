# E334: fresh supplied-system refusal controls and close-model limits

Independent exact audit PASS; 5/5 registered gates PASS. The fixedhybrid refuses 95/96strong/new-source cases and 0/48close-channel cases, with 0/96included-null refusals. Overalloutside refusal is 95/144; **the96-case strong-power gate excludes the separately reported48close cases by preregistration**, not by outcome. [Protocol](../experiments/E334_fresh_structured_refusal_protocol.md); [validation](../results/E334/v1/validation.json).

## New data and fixed comparison

Full generator/producer/auditor/code/protocol were frozen before E333old-stream grading. Each of240new IIDstreams contains512outputs. Includednull96cover all48original profiles/twonewseeds; closechannel48use S0epsilon9/40; strongchannel48use S1epsilon13/20; newsource48use independently fixed ac/bd/abcd/dcba-centered counts at epsilon1/5. Bothchangedchannelweights are off the nine-interiortenthalternativegrid. Epsilon is a background actionweight, not a per-character error rate. Allsamplinguses exact integerweights;240uniqueseeds have no E325/E327reuse.

All72outside profiles have positive21-bin support and zero exactnull-vector matches; all72are distinct, retained without forced merging. Newcountsdiffer from everyoldsource relabelling. The same completewindow of outputlength0..2uses eachmodel's own normalization; this is not unconditioned natural text. The producersees only new source-blind outputs; all decisions freeze before answergrading. Truecandidateclass accuracy exists only for included cases, not outsidecases.

Nullfamily,24coherent alias descriptions/profile,432structured alternatives, thresholds20/checkpoints1/8/64/192/512 and allthree numerators remain unchanged. The primary is the fixed50/50whole-sequencehybrid, not a postoutcome winner. Allmechanisms are shared across a stream. GeneralorderedDirichletalpha1/2 has no multinomial coefficient. Relativeclassconfidence≥95%is diagnostic only; maximumsingle-descriptionposterior is classmaximum/24, never above1/24.

## Observations at512outputs

| Role | Numerator | Streams | Current refusal | Any refusal | Class confidence ≥95% | Confident and never refused | Unique correct included class |
|---|---|---:|---:|---:|---:|---:|---:|
| in_family | GENERAL | 96 | 0 | 0 | 96 | 96 | 96 |
| in_family | STRUCTURED | 96 | 0 | 0 | 96 | 96 | 96 |
| in_family | HYBRID | 96 | 0 | 0 | 96 | 96 | 96 |
| close_channel | GENERAL | 48 | 0 | 0 | 48 | 48 | not defined |
| close_channel | STRUCTURED | 48 | 0 | 0 | 48 | 48 | not defined |
| close_channel | HYBRID | 48 | 0 | 0 | 48 | 48 | not defined |
| strong_channel | GENERAL | 48 | 0 | 0 | 36 | 36 | not defined |
| strong_channel | STRUCTURED | 48 | 48 | 48 | 36 | 0 | not defined |
| strong_channel | HYBRID | 48 | 47 | 47 | 36 | 1 | not defined |
| new_source | GENERAL | 48 | 48 | 48 | 37 | 0 | not defined |
| new_source | STRUCTURED | 48 | 0 | 0 | 37 | 37 | not defined |
| new_source | HYBRID | 48 | 48 | 48 | 37 | 0 | not defined |

Allcheckpoint grades and unrefused outside cases preserve every failure. 48/48close-channel streams are class-confident and never refused by the primaryhybrid. Confidence is computed in the same suppliednullfamily for allnumerators, not three independent replications. Currentrefusal and priorcrossing are distinct.

Registered gates:

- full_fixture_profile_stream_score_agreement: **PASS**.
- hybrid_infamily_atmost8: **PASS**.
- hybrid_strong_source_joint_atleast72_and_each24: **PASS**.
- all_alias_relative_confidence_exact: **PASS**.
- operational: **PASS**.

## Exact checks, interpretation and limits

Independent original-word/labelled-path enumeration reproduces1,512outside bins/398,952originalterms/514,152matched paths, allwindow normalizers, keys/counts/actionweights and all240sampled streams. DirectFractionproducts reconstruct1,200checkpoints/3,600numerator records, confidence/ties/aliascap and exactprobabilityreceipts. All44scientificfixturespass, including8newclassdiagnosticchecks. Generator3.545s; producer211.846s/peak40.03MiB. Independentmath4001.861s/total4045.537s;37,095priorbindingsintact. Allthreeguardsclosed/no diskfaults.

This is fresh syntheticdata under suppliedsmallmechanisms, not externalreplication, an unselected universe of writing systems, or manuscriptcalibration. The finitebenchmark criteria are descriptive; the per-streamIIDfalse-refusal guarantee comes from the proper-numerator method, not thesecounts. It cannot be transferred to dependent manuscript words or many simultaneous streams. A closewrongmodel can remain unrefused and highlyconfident. Nonrejection never identifies the source or proves a key/sound/meaning. Coherentlabelaliasesremain even where an observableclass is recovered.

E327original generalpowerFAIL remains; E333was adaptive. No rate/source/seed/sample/threshold/numeratorselection follows theseoutcomes. Closecases remain in the overall144outside denominator and are not hidden by thestronggate. E329originalfive-fold nativefailure and E330limitedfallbackresult remain separate. CPUonly;noGPU/Azure/publication/contact/reset. Next new auditedinternalpaper v0.5and a separatelyfrozen specificnative whole-token/physicalevidence question; close this bounded controlfamily rather than an endlessrategrid.

## Plain-language explanation

**Question.** Does the improved refusal rule work on different new examples, and what does it still miss?

**Approach.** Keep the rule fixed. Generate new examples from an included model, a strongly changed writing process, a new sourcepattern and a verysmall writing-process change. Check everycalculation independently.

**Findings.** The combinedtest catches 95of96strong/new-source cases and 0of48subtlychanged cases; it rejects 0of96includedcases. 48subtlychanged cases remain highlyconfident and unrefused.

**Limitations.** These are small artificialsystems. Missing a subtlechange shows why confidence and lackofrejection still cannot establish a correct decipherment.

**Next step.** Preserve these successes and limits in the internalpaper, then test a specificmanuscriptmechanism with independentphysical/history constraints.
