# E087 — Source views and frozen source-group usage, v1

Registered 2026-09-27 before any new-source tokenization or lexical summaries. E086 readings and raw sources remain immutable. This is preparation for domain-transfer controls, not language identification. No native text or holdout access.

## Source groups before features

Latin: retain book1 (preface/contents) as documentary excluded material. Books2..37 are indivisible groups, including all their paragraph readings regardless of chapter. Rank the 36 literal book IDs by SHA256 of UTF8 `E087|LA|` plus book ID, with lexical ID tie break. First22 are fit, next7 calibration, last7 evaluation. Original source order determines later passage order. No book content or length determines assignment.

English: the E085 frozen heading inventory indices6..331 inclusive define 326 herbal entries, ending at the next entry or annex boundary332. IDs are `entry:` plus zero-padded inventory index. Whole entries stay together. The two E085 inspected entries6 and7 are forced into fit. Rank the other324 IDs by SHA256 of UTF8 `E087|EN|` plus ID. First194 also fit (196 total), next65 calibration, last65 evaluation. Use paragraph records beginning within entry byte boundaries. Headings are structural labels rather than target words. Material outside entries, including main-section preamble, remains excluded documentary content. Paragraphs inside explicit transcriber/Gutenberg roles are excluded even if positioned in an entry. No new thematic or botanical selection.

Hebrew: all44 introduction paragraphs are descriptive-only, never a budget-matched train/test corpus. No mixture with other edition labels. Arabic remains deferred.

Save group IDs, byte bounds, roles, paragraph IDs and source hashes, then freeze before tokenization. Raw parsing/structural inventories in E085/E086 already touched all source bytes; this is a prospective feature/evaluation split, not a claim of pristine document blindness. E085 samples are fitting or documentary excluded; existing native split/exposure rules stay unchanged.

## New named views and offsets

LA_E086_ASCII26: E086 MAIN_WITH_ADDITIONS paragraph text; lowercase, delete internal straight/curly apostrophes, expand lowercase ae/oe ligatures to ae/oe, accept only nonempty a-z results. EN_E086_ASCII26: E086 MAIN_DISPLAY; lowercase, delete internal straight/curly apostrophes, accept only nonempty a-z results. No ligature expansion in English, matching the older English normalization rather than silently borrowing Latin rules. HE_E086_FINAL: keep Hebrew alef..tav including five final letters; drop only Hebrew-named combining marks; require a nonempty entirely Hebrew-letter result. These are new source-specific identifiers, not replacements for E055 views.

Segment maximal runs of Unicode letter/mark characters, allowing straight/curly apostrophes only when both adjacent characters are letters/marks. Everything else is a retained delimiter span. Each span carries exact offsets and text in the E086 parsed paragraph string; mapping back to original bytes is through the immutable paragraph and event ledger, not a false one-to-one byte mapping across markup. Preserve all word spans, even unsupported scripts/marks, with eligible flag and reason. Orphan marks, foreign letters, unexpanded ligatures or accented letters outside the fixed alphabet are ineligible, never transliterated or removed to improve results. No Unicode normalization, diacritic folding, j/i or u/v merging, spelling correction, dictionary filtering or line-break repair. Record adjacent hyphen/dash-delimiter flags; do not discard these words in the primary view. Quotes, biblical citations, foreign passages and editorial additions are not semantically filtered. Save paragraph annotation flags.

Token IDs combine language, source paragraph path/index and span index. Source order and paragraph boundaries remain explicit. No learned alphabet: Latin/English always a-z; Hebrew always the27 Hebrew letters/finals. Tests cover spans/roundtrip, marks, ligatures, apostrophes, unsupported scripts, linebreaks and split membership.

## Preparation and evaluation gate

Only fit Latin/English and descriptive Hebrew are tokenized now. Calibration/evaluation paragraphs remain references, with no words, token counts, vocabulary or model summaries emitted. Report fit-only eligibility counts, alphabet support, source-group totals and whether20,000 eligible fitting words exist; insufficient support remains a failure, with no replacement groups or duplicated text. This eligibility gate is preparation, not a model result. Future model fitting uses first20,000 eligible words in original source order, resetting context at paragraph and gaps; register the exact experiment before using it. Reserved query selection and any aggregation wait for a separately frozen model/evaluation protocol.

Predictions: Latin/English likely have sufficient fitting material; Hebrew may be too small. Historical/editorial spelling and foreign material may require explicit exclusions under the deliberately fixed alphabets. Do not expand views based on these results during E087.

Independent verification reconstructs group assignment and source paragraphs, checks every span with a separate scanner and normalization reference, all eligibility reasons and offsets, disjoint IDs, absence of reserved text, frozen hashes and prior seals. CPU target under5minutes, hard timeout10minutes; storage under100MB; per-source checkpoints. Plain-language report and local commit required.
