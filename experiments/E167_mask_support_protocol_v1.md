# E167: Frozen FIT annotation-support information audit

## Registration and scope

Drafted before E166 CAL text/pixels were acquired. Register only after prior verifications; use the fixed four E165 round800 models and four already-exposed E160 FITpictures. No CAL-derived feature, threshold, label or model choice; no native data, source download or fitting. All194valid supplied masks define coverage, including rows excluded by text/feasibility screening. Preserve original source versions, boxes, masks, labels and overlap uncertainty. This is adaptive image-support sensitivity, not a contour repair or physicalglyph truth test.

## Exact intervention

For each of92readyFITrows, reconstruct its original source grayscale crop and supplied Boolean mask. Sum every valid mask into its original frame with literal pixel coordinates. Three support masks: full original support; unique support original AND coverage==1; ambiguous support original AND coverage>1. Unique and ambiguous partition the full support exactly. Keep sourcebox,originalwidth/height,32pxaspectresize,RTL/time/context features41 and editorial target identical. Onlyoutside-intervention support becomeswhite through the unchanged frontend. Empty intervention masks remain in evaluation with the full original reference, so their error is intentional degradation rather than missing-row success. Save all support masks/features/profilecounts/source hashes. Original full features mustmatch E160 and fulloutputs mustmatch E165 before interpretation.

Allfourarms/twodecoders/threesupports/92rows=2208outputs. No support threshold, source subset, geometry adjustment or selected corruption/noise. Per-source metrics and equal-source macros remain distinct; every line contributes in every support condition.

## Predictions

Primary: complete work and paired_4beam unique-support equal-sourceCER <=full-supportmacro+.10, while paired_4unique support strictlybeats matching mispaired_4unique-support CER in eachsource. Secondary: paired_4beam ambiguous-supportmacroCER >=unique-supportmacroCER. Require full-source reconstruction and alloutputs; preservefailures without changing the10percentagepoint engineering margin. Such a pass would show information retained under this intervention, not whether ambiguous ink belongs to a target, neighbor, drawing or shared boundary.

## Verification and resource limits

Source-free literalmask/box/coverage/partition/no-wrap/empty/no-mutation fixtures plus existing source/polygon/frontend/CTC/beam/nonlinear controls before registration. Independent framecoverage/per-pixel partition/rawcrop and scalarfeature reconstruction, originalfeature/output equivalence, alltranscripts/editmetrics/exactgraphprobabilities/beam bounds, macro/prediction recomputation and prior hashes. Report maskareas as annotation support rather than physical glyph measurements; arbitrarypixel erasure and model failure do not validate revised labels.

CPUonly, expected10–18minutesinferenceplusverification, under10MBnewartifacts. Cap1500seconds aftercompletedoutput, append/progress every46outputs. Retain partial endpoints as incomplete; no checkpoint/model selection. Notifybeforelive. NoGPU/Azure/newsource/nativeexposure. CAL/text remainsoutside this design; afterE166its exposed evaluation isneverfresh confirmation or fitmaterial. Native/externalFINAL/unselected/author-test closures stayintact.
