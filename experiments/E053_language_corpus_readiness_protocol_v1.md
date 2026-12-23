# E053 v1 - Known-language text corpus readiness audit

Frozen 2026-09-22 before new web discovery/acquisition. Documentary/data readiness only. No native or foreign language-distance, classifier, repetition-frequency or decipherment experiment. Distinct from E038 handwriting-terminal-form readiness; machine editions cannot become glyph controls by passing this audit.

## Candidate and discovery limits

Freeze four language slots: Hebrew, Arabic, Latin, English. Seek a publicly available biblical text edition for each, because Hauer-Kondrak used Hebrew biblical material and related genre is useful for known-answer calibration. This does not assume Voynich is biblical or medieval spelling matches modern editions. Initial queries, one per slot: Hebrew Bible WLC XML Open Scriptures license; Arabic Van Dyck Bible USFM public domain; Latin Vulgate Clementine USFM public domain; World English Bible USFM public domain. Primary publisher/maintainer sources only for decisions. Search results are discovery, not authority. Follow at most two primary candidate families per slot in discovery order; record failures, never select by resemblance to Voynich. Maximum8 initial/follow-up search queries total; direct primary-page follows are allowed within acquisition caps.

## Acquisition caps and preservation

At most24 retained remote payloads,20MB per asset,60MB total. Metadata, licenses, version records and a compact machine-text archive may be acquired. Read headers/declared sizes first; enforce streamed body cap if size missing. No large model, image corpus, login, access-control workaround, payment, cloud resource or contact. Use normal TLS; preserve retrieval errors. Pin available immutable Git commits/blobs when applicable; otherwise label an acquisition-time byte version with URL, UTC, headers and SHA256 rather than invent a release identity. Keep raw bytes in data/raw/E053_sources and all logs/manifests inside project. ZIP extraction must reject absolute/traversal paths and excessive expansion (100MB), preserve original archive and checksums, and remain inside a dedicated cache directory.

## Gates

For each slot record G1 language and edition identity (including translations, mixed-language portions and uncertain dates); G2 explicit local text-reuse rights, not merely code license; G3 machine-readable text with stable book/chapter/verse identifiers; G4 raw text/markup and critical orthographic conventions inspectable without silent normalization; G5 grouping inventory sufficient for a prospective control benchmark (at least five identified books, with chapters recorded). Unknown does not pass. G5 is logistics, not a power calculation or independence proof.

A minimum inspected sample is Genesis1:1-5 and Exodus1:1-5, in canonical source order, preserving any footnotes, alternate readings, word markers, diacritics, ligatures, final forms, punctuation and boundary marks. If exact sample absent, mark unknown rather than substitute. Inventory book/chapter/verse IDs and raw character presence for normalization planning is permitted; no pattern-distance or content-derived language ranking. Explicitly distinguish script from language; Biblical Hebrew resources can include Aramaic, and parallel editions may divide verses differently. Do not claim exact translation alignment before checking it.

Preserve unresolved tokenization/normalization choices. Prospective Hebrew pointed/unpointed/final-form-folded variants and Arabic diacritics/letter-normalization policies must be frozen in a later parser/benchmark protocol before metric outcomes. Do not normalize this audit into a ready-made favorable comparison. The raw source's self-reported language does not guarantee every verse is monolingual.

## Decision and verification

Acquisition/data-readiness passes only when G1-G5 are documented from primary contents and sample/inventory checks. Benchmark execution remains separately gated by a frozen parser, grouping/split, equal-budget plan, known-answer controls and open-set rejection strategy. Do not claim historical comparability or replicate unavailable Hauer-Kondrak inputs. Each failed slot remains visible; no silent replacement language.

Independently verify cached payload hashes, archive safety/manifest, version pins where available, sample locators and inventory counts. Documentary rights/linguistic judgments are reviewed as such, not called independently proven science. The final report needs plain-language question, findings, limitations and next step. Local CPU only; no native holdout computation. Continue research only after this audit's preservation checkpoint.
