# E175: Deterministic FIT-page corner challenge with score-blind provisional annotation

## Question and scope

Do fixed reader outputs on natural-page corner crops reveal a failure that synthetic backgrounds miss? This is an adaptive FIT-only descriptive challenge, not an independent-source benchmark or gold empty-paper dataset. Freeze all four E172round600readers, exact four existing E160JPEGs, corner geometry, frontend and positive-control identity before crops/annotations/scores. Preserve the sealed [proposal](E175_design_brief.md). No CAL, native, externalFINAL, unselected or author-test pixels/content are parsed.

## Phase 1: exact crops and provisional review

Exactly four192-by192pixel corner boxes per source in top-left,top-right,bottom-left,bottom-right order. Images must be at least192square; fail rather than resize/move/replace a candidate. Use half-open source coordinates and exact decodedRGBpixels. Retain all16candidatecrops plus exact source/crop hashes. No outcome-dependent paper sampling. The square view gives16feature-time steps; it is shorter than many training lines and cannot test long-sequence refusal adequately.

Before candidate model inference, create and freeze a complete provisional assistant visual ledger. For each crop preserve independently selectable flags for visible writing/other marks, edge/binding/outside-paper, faint/undecidable detail and apparently writing-free paper, plus a short rationale. Do not force mutually exclusive judgments or assign phonetics/transcription. Apparently empty requires no visible writing/mark/edge/outside-paper uncertainty under this single review, but remains unblinded-to-source and not independently adjudicated truth. Preserve all doubts and allcases. Freeze ledgerhash/localcommit before any candidate logits/outputs.

The four positive controls are the firstE172training-manifest row in original order for eachFITsource, with unchanged fullsourcebox/suppliedmask/literalreference. No other line or label is chosen. These are old supervised practice rows, not new source evidence.

## Phase 2: frozen descriptive reading

After annotationfreeze, read all16candidates with fullsquare mask, unchanged32pxgray/aspect/RTL/twohorizontalpixels/coarse/fine features, everyarm and greedy/beam32. Empty is a reference hypothesis for everycandidate; it is not declared groundtruth on visible/uncertain marks. Report every transcript, selected/empty CTC probability and prunedbeambounds alongside the frozen annotation. Never call answers on marked/uncertain corners false text. Count nonempty answers on provisionally writing-free paper only with that qualification; no population rate, calibratedthreshold or proof of reliable refusal.

Replay the four positive controls and require every32recreatedoriginalresult to match E172's corresponding record exactly. Candidate outputs128+positive32=160. Primary correctness prediction requires all20sourcecrops/features verified, all160outputs complete and all32positivecontrols match. This prediction does not require naturalpaperrefusal success. Secondary descriptive counts retain categories/arms/decoders/allsourcecases, with zero-denominator cases reported as unassessable, not PASS. No fitting,thresholdchoice,caseomission,source-specific preprocessing or selectedwinner.

## Independent checks and operations

Register source/endpoint/code/protocol/fixturehashes before extraction. Verify allrawsourcebytes, exact half-open crop pixels, cornergeometry, masks and references; independently scalarreconstructallfeatures/logits, allgreedy/beamoutputs/graphs/bounds/annotationsummaries and priorsealedhashes. Geometry/software verification does not certify a human visual label. Reviewpacket stores all16PNGcrops and fullledger without uploading/contact/publication or rights upgrade.

CPUexpected5–10minutes including verification, under10MB, flush eachoutput/savefeatures beforeinference, bounded1800secaftercompletedunit; notifymachine-boundrun/20secstorageguard/stopandnotifyonnewerrors. NoGPU/Azure. AllartifactsinsideVoynichAI. Everyreportplainlanguage. Preserve allfailedattempts and separatelyversionanyexecutionamendment; no silentrerunoverwrite.
