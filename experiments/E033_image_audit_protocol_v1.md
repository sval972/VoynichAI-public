# E033: bounded manuscript-image and source audit of r/m prediction

Frozen 2026-09-20 before new case selection or image inspection. Ten registered case slots; diagnostic, not confirmatory. Preserved E033 design remains unchanged.

## Plain-language explanation

Check actual manuscript marks behind a small selection of model successes, failures and ordinary comparison cases. Keep unclear readings and missing mappings unresolved. No new sound values, transcription corrections, botanical names or language claims follow from this audit.

## Metadata-only feasibility audit

E032 primary ZL ALL_EVA has 782 eligible r/m events: interior_r583, interior_m41, last_r58, last_m100. Twenty-three occur in physical group f24. At 373 event positions the complete source locus differs between ZL and IT (not necessarily that token). Strict matched material covers 87 transcription page identifiers, 64 with a unique exact ordinary-folio label in the 213-canvas Yale inventory. The other 23 involve composite/foldout labels. No automatic token/line pixel coordinates exist in E030. E003's five saved crop regions cover f106r/f106v/f78v with provisional rather than independent glyph adjudication. These counts were inspected before this protocol; no new raster was viewed.

## Fixed sampling frame and algorithm

Anchor on ZL strict matched ALL_EVA affected rows already saved by E032. Never treat token indices as aligned across different witness tokenizations. Full ZL/IT locus strings accompany each case, with token-level correspondence left to review. Every event retains original source and score IDs. Training split and source hashes must verify.

Stable hash rank = SHA256 of UTF8 'E033-v1|' + supplied key, ascending with event ID tie-break. Gain = saved BASE loss minus LINE loss for the original token, not the whole-folio mean.

D1: smallest gain among f24 events, tie by ID. D2: smallest gain outside f24. D3: largest gain in the complete frame (tie by ID). D4: hash-smallest event with differing complete ZL/IT token lists, key 'disagreement|'+event ID. Do not call D4 a confirmed r/m disagreement.

P1/P2: restrict to events whose complete ZL/IT token lists agree and whose two hypothetical variants have compatible standalone STA units. Find bases having at least one interior_r and one last_m event. Choose the hash-smallest base (key 'pair|'+base). Within that base choose hash-smallest interior_r and last_m (key 'pair-event|'+ID). These are two literal forms sharing a transcription prefix, not independently identified linguistic stems.

C1-C4: one hash-smallest event per stratum, in this order interior_r, interior_m, last_r, last_m, with key 'control|'+stratum+'|'+ID. This stratified comparison panel ignores scores and image availability; it is not a simple random manuscript sample. Selection deterministically fixes scores only afterward. Do not filter away duplicates across slots: preserve them and count unique events/pages separately. If any slot has no candidate, retain an explicit empty slot. No replacement after seeing images, mapping failures, scores or readability.

Save all frame event IDs/ranks and a ten-slot manifest with complete original loci, source provenance, choice probabilities/gain, folio/fold, role and compatibility. Freeze its hash/timestamp before downloading/viewing new pixels.

## Image scope and review

For each selected page require exactly one Yale canvas label {'none':[page without initial f]}. No fuzzy matching, composite-page inference or new alignment model. Non-exact pages are unresolved mapping failures and receive no new download. Existing exact-page cache can be reused with its pinned hash. Require unique training assignment before download. Budget <=10 original images, <=30 MB each, expected typical total under30 MB and a few minutes, max300 MB. No GPU/Azure, no unattended job. On network errors preserve request/failure and retry the same public URL at most once; no authentication workaround. No replacement source or case.

Use the advertised original JPEG with recorded URL, redirect, dimensions, bytes, SHA256 and attribution to Cipher manuscript (Voynich manuscript), Beinecke MS 408, Yale University Library. Preserve Yale provider statement and absence of a top-level rights URI; do not label images CC0. Local research review only, no external publication. Consult Yale's reuse policy and retain any access failures. Original caches remain outside version control with versioned hashes.

First inspect an explicitly resized whole-page overview for layout/page mapping, then source-pixel rectangular regions. Save original coordinates and crop hashes; no sharpening, reconstruction or resampling of evidence crops. Selection is frozen but manual localization/crop choice necessarily follows inspection. Limit each mapped case to overview plus at most three localization/detail crops; preserve every attempted crop. Do not assert token identification from numerical line order alone: compare neighboring token groups and locus start/end; document confidence and uncertainty. A page/line match does not automatically validate every glyph or gap. The reviewer knows scores and source readings; no blinded or independent paleographic review is claimed.

Record per slot: exact-map status, source lines, image/crop IDs, page/row and token-localization confidence, visible line-end status, token separation, terminal-mark description without sound assignment, source agreement/disagreement scope, damage/overlap concerns and unresolved questions. Distinguish a provisional visual match from confident reading. No corpus modification, inferred missing letter, new statistical refit or percent deciphered.

## Gates and scientific decision

Operational review coverage gate: at least six of ten slots have a localized line and candidate token; include D1/f24, at least one selected r and m, and interior and last roles. Slots may overlap; report unique occurrences too. Passing does not establish correct reading or common-letter identity. If localization/availability fails, keep the failure and design a metadata/alignment follow-up rather than declare a mechanistic result. Even a passed pilot requires independent paleographic work for allography or abbreviation claims. Register any future transcription sensitivity separately and retain original readings.

Independently rebuild selection, ranks, scores, source membership and canvas mapping; test tie handling, stratum completeness, score-independent control selection and duplicate preservation using synthetic records. Verify source hashes/dimensions, crop rectangles and exact source pixel equality. Human/AI visual judgments cannot be independently validated by hash/code tests. Preserve all prior seals; report plain-language results, every failed slot and limitations; update live indexes and local commit. No held-out computation, no literature-language search and no E032 model tuning.
