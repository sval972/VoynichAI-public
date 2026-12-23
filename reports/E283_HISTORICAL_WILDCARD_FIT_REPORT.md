_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E283: historical mark-length fitting without supplied expansion spellings

Independent arithmetic audit PASS; one of four registered research gates PASS and three FAIL. The length-only latent fit recovers 356/500 originals, including 103/181 abbreviated originals, below uniform-rate 363/500 and 110/181. Full-support predictive losses remain infinite. [Protocol](../experiments/E283_historical_wildcard_fit_protocol.md); [validation](../results/E283/v2/validation.json).

## What was removed and retained


Five models use 60 fixed latent updates from zero log weights, ridge one, no restarts or positional features. Only after all fits complete are the existing 427 observation queries passed into new wildcard inverse scoring. Their old supplied-expansion candidates are ignored. Original answers enter assessment after all new probability vectors are saved. Binary64 probabilities and a 1e-12 mode tie rule are explicit.

## Results

| Outcome | Uniform lengths | Learned lengths |
|---|---:|---:|
| Exact original, all 500 | 363 | 356 |
| Exact original, 181 abbreviated | 110 | 103 |
| Exact original, 319 unchanged | 253 | 253 |
| Observations with positive evidence | 421 | 421 |
| Original absent from positive candidates | 83 | 83 |
| Wrong mode with posterior at least .99 | 0 | 0 |
| Common-support mean bits/word, 421 observations | 30.784148 | 21.596429 |

All five fits complete with penalized progress and all 500 cases/427 queries complete: PASS. The at-least-425-overall/100-abbreviated recovery gate FAILS because overall recovery is 356. Improving abbreviated recovery over uniform FAILS: 103 versus 110. Full-support predictive superiority over the frozen RAW model FAILS: 79 unsupported observations retain infinite model loss.

The 421 positive/common-support observations show learned loss 21.596429 versus uniform 30.784148, but the frozen RAW loss is 10.450843. Equal-page learned loss 21.905242 also loses to RAW 10.721964. This subset excludes failures and is not full-data predictive success. RAW also retains its original full-data zero-probability case. Two mode ties are preserved, not unique readings; zero confident errors on this selected sample does not establish calibration.

E278's supplied-spelling latent model recovered 489/500 with a different open/lexical mixture prior. That comparison changes topology, prior/support and parameter availability together, and is not a matched spelling-only ablation. Here 83 originals are outside positive candidates, including 66 unchanged and 17 abbreviated originals. Even where support exists, length preference does not identify spelling.

## Verification and preserved execution failure

The independent per-word suffix/prefix recurrence and scientifically checked literal-equality signature grouping verify 305 training likelihoods, 15 selected M-step gradients, all training candidate bindings, every new target candidate set by full dictionary scans, 269,768 target conditional-word/posterior/moment checks, 1,000 truth assessments and all six summary groups. Thirty-three scientific fixtures pass. No producer graph kernel supplies expected values; prior seals remain unchanged.

All five original fits completed in about 58 seconds before a tuple-key JSON serialization failure at the first 25-query checkpoint. Exception checkpoint saving encountered the same error, so those in-memory vectors were not saved. Original fits, code, query metadata, checkpoints and closed traceback remain. A frozen v2 resume reuses unchanged models and the original evaluation tail verbatim, adding only an encode wrapper for gzip serialization. No refit, candidates, prior, tie rule, predictions or scoring formula changed. Evaluation resume took 35.568 seconds; independent audit 83.209 seconds. The failed original guard ran 62.323 seconds. Peak evaluation memory 247.8 MiB. This was a software failure, with no physical storage events.

## Inference and next direction

The observation is that likelihood improved while recovery declined. The inference is that fitting mark lengths alone is insufficient for this declared historical control; this does not reject all abbreviation systems. Unknown spelling rules and closed-dictionary omissions are distinct unresolved problems. Close the length-only rate/restart grid.

Next register extraction of posterior expected expansion spellings from the unchanged training fits, using all candidate words and abbreviation paths rather than occurrence-level original answers. Qualify the expansion-edge arithmetic independently. Freeze a rule-proposal procedure before outcomes, then compare proposals with the historical annotated inventory only as an assessment. If informative, register a separate sparse spelling-rule model with a small wildcard background and a matched background-only control; preserve proper action normalization and missing-word failures. No native language, letter value or reading is adopted.

## Plain-language explanation

**Question.** Can the model work out historical abbreviations when we tell it the dictionary and ordinary letters, but stop giving it the abbreviation meanings?

**Approach.** I let every mark stand for many possible short stretches, trained on written words without their individual expanded answers, and tested 500 existing historical examples.

**Findings.** Learning the preferred lengths made the written text more probable, but recovered fewer correct originals: 103 abbreviated words versus 110 with neutral preferences. Many words were also missing from the closed dictionary. This is a useful negative result, not a decipherment breakthrough.

**Limitations.** The historical control still supplies advantages we lack for Voynich: a language dictionary, ordinary letter values and recognizable marks. Better statistical fit does not guarantee the intended reading.

**Next step.** Infer which actual letter sequences the marks may replace, preserve competing proposals, and check those proposals before building the next model.
