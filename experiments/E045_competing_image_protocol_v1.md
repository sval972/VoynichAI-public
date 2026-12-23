# E045 v1 — Competing-tail source-image pilot

Frozen 2026-09-22 before new selection counts or pixels. Inputs: sealed E044 events/ambiguity; E030 complete strict matched records; E008 unit assignments already checked; frozen main split; Yale canvas inventory; existing E034 documented crosswalks/masks; prior image-exposure ledgers. No new model, native statistics beyond selection accounting, literature search or holdout text.

## Selection

Anchor on eligible ZL E044 events with canonical-boundary compatibility for RM, LM and IIN_M only. Require complete original ZL/IT locus token lists identical, not merely an assumed aligned index; preserve full lines and witness source hashes. IT and ZL are not independent samples. The restricted frame is source-agreeing and excludes uncertain/disagreeing material; record all excluded E044 candidates with reasons in the frame. Selection is exploratory after E044, not a fresh confirmation.

rank(key)=SHA256(UTF8('E045-v1|'+key)), ascending; tie by the full key. Same-folio means frozen physical folio group, so constituent pages can differ. No image availability or gain participates.

P_RM_A/P_RM_M, P_LM_A/P_LM_M, P_IIN_M_A/P_IIN_M_M: for each relation find base/folio groups having eligible interior A and last B=m. Choose group with smallest rank('pair|'+relation+'|'+base+'|'+folio). Choose one event for each side with rank('event|'+event_id). If no qualifying group, retain both empty slots.

A_M/A_1/A_2/A_3: find unique m occurrences among the eligible frame with at least two distinct counterpart strings actually present in eligible opposite-A events of the same relation/base/folio. Choose anchor by rank('ambiguous|'+occurrence_id). List its distinct observed counterpart strings in lexicographic order, at most three (only three registered relations); select one eligible partner per string by rank('event|'+event_id). Preserve every relation proposal even if two relations imply the same string. Unused partner slots remain empty. No requirement that the ambiguous anchor be line-last. If no anchor exists, retain four empty slots.

R_M/R_A: across the three relations find base/folio groups containing eligible interior B=m and last A. Choose group by rank('reverse|'+relation+'|'+base+'|'+folio), and each event by rank('event|'+event_id). Retain empty slots if none.

Exactly12 slots; duplicates across bundles are retained and counted separately from unique occurrences. Save entire frame with exclusions, candidate group lists/ranks, full possible ambiguity proposals and chosen records. No post-pixel replacement. Hash/timestamp freeze before acquisition. Prior E033/E034 selected/viewed loci/pages flagged, not used to exclude or favor cases. Full-locus agreement is a selection constraint, not independent handwriting validation.

## Mapping and exposure

After selection, use a unique exact Yale label {'none':[page without f]} or the already documented E034 page-to-canvas entry for that exact page. No fuzzy matches, new crosswalk search or inferred label aliases. Unmapped cases stay unresolved. Require selected page uniquely training. E034 composite pages inherit unchanged documented surfaces, training checks and protective envelopes, including f85r1 [500,150,2600,3600]. Exact ordinary-page scans get a fixed conservative envelope [ceil(.08*w),ceil(.04*h),floor(.92*w),floor(.96*h)], frozen before pixels to reduce edge exposure. It is a heuristic protective mask, not an established folio boundary; stop if target lies outside and never widen. No unknown adjacent text transcription/alignment. Disclose any visible incidental fragments.

Freeze mapping and source hashes before first new pixels. Reuse pinned original caches where available, otherwise download the advertised original public Yale JPEG only. <=12 distinct original images, <=30MB each, <=360MB total, <=2 attempts per URL, timeout45s. Expected a few minutes and tens of MB; no unattended/GPU/Azure run. Verify dimensions/bytes and preserve failure attempts. No authentication workaround. Local research use under preserved E033 source/rights assessment; no claim of CC0 or permission to republish scans.

## Review and stopping

Create one masked overview per unique page (width<=1000, viewing aid). Up to three exact source-pixel rectangles per unique selected locus, shared across duplicate slots; preserve every attempt. No sharpening, synthetic enhancement or missing-sign reconstruction. Localize page, line and candidate token separately using neighboring groups/start/end, not line ordinal alone. Record uncertain alignments, visible terminal-shape description, literal prefix compatibility, m elevation versus local baseline, following same-line text, spacing/damage and whether outside mask. Review knows transcriptions/roles and is not blinded or independent paleography. Qualitative source-guided descriptions only; no inferred letter identity, expansion, sound or language.

Operational coverage: at least one localized ordinary comparison pair and at least one localized ambiguous anchor with two distinct partners. Report pass/fail with every slot even if incomplete. This is not an evidential threshold for a writing mechanism. Do not extend the sample to pass. A small visual pilot cannot estimate population frequencies or establish common meaning. Close the pilot at its bounds; choose a separately registered discriminating experiment if pictures do not resolve mechanism.

Independently reconstruct ranks, frame exclusions, same-folio support, witness agreement, duplicates, mapping/split/envelopes, pre-pixel timestamp and exact crop pixels. Scientific tests cover empty slots, competing relations/strings, tie stability, source-disagreement exclusion and reverse-role selection. Code checks do not verify visual judgments. Report includes plain-language explanation; preserve all prior seals and failures, then local commit.
