# E677: exact author-manifest IDs and older source-answer correspondence

LR082preserves3raw authorfiles(93444bytes/1814physicalrows), no parser/comparison
yet. E674retains1819BODY+CATCHWORDformat-pair candidates from older sources.
Allsources are wholework exposed DEVELOPMENT, sourcevalid/testnames never
project-blind evaluation. No new downloads/images/nativeprotected text/model.

Before content comparison, implement/test a lossless UTF8/LFphysical-line
index. Recognize CRLFonly as exact delimiter, retain every unfinished line.
Split at FIRSTTAB: precedingbytes identifier, followingbytes payload, no strip.
IDgrammar exactASCIIpositive canonical decimals `[1-9][0-9]*-[1-9][0-9]*`.
All invalid/empty/noTABrows, duplicates and byte intervals retained explicitly.
No repair, canonicalization, sorting substitution or inferred missing targets.

Older source candidateIDs are the exact E674page_id plus within-page ordinal
over BODYandCATCHWORDcandidatepairs in preserved source order, starting1/reset
atpagechange. No comments/blank/header count, no image truth assertion. Old
answerpayload removes only its recorded newline delimiter, retaining all ASCII
layout and catchwordhash. Preserve E673/E674rowindices/rawbyteorigin pointers.

Compare all unionIDs, retaining source rows separately. Duplicate/invalid IDs
block one-to-one pairing. No fuzzyrealignment/nearestline matching. For each
uniquepair report three frozen literal views: RAW_PAYLOAD(primary),
ASCII_OUTER_TRIM(removeonlyouterspace/tab), NONLAYOUT(deleteUnicodewhitespace).
No casefold, Unicode normalization, tokenization, punctuation/logogram/brace/
hash edits. All views are diagnostics, never new corrected groundtruth.
Keep sourceonly/authoronly/changed/exactrows and projectedstrings/references.

Report authorsplitIDduplicates/intersections and page-IDsets/intersections,
without treating page-IDas actual writer independence. Missingmetadata remains
unknown. Count1814versus1819does not prove exactly5omissions or equivalent units.

Predictions/criteria: P1parserlosslessness and byte-origin reconstruction pass
fixtures plus2048seed677sourcefreecases; invalidIDsnever silently qualify.
P2comparison reproduces all retained source and authorrows, each pairtraceable,
including all mismatch/duplicate/missing outcomes. No expected readiness pass.
P3without newsourceanswers/heuristics this is source-fidelity qualification,
not decipherment, keylearning or proof eitheransweredition is correct.

Freeze code/qualification/native-free inputs before comparison and outputbefore
independent audit. Sourcefreefixtures test Unicodebytes, firstTAB, CRLF, BOM,
EOF, invalid/duplicate IDs, inserted/deletedrows, outer/internalwhitespace,
catchwordhashandcase. Independent checker uses rawbyte scanning and exactIDs,
not producerparser/comparator. Shared externalJSON/UTF8primitives disclosed.

CPUunder2minutes/stage,600s/128MiBtotal,cache/E677_STOP_AFTER_CURRENT_STAGE.
Allfileslocal, preserve all negatives/logicalfailures/censors. Disk154/NTFS140
haltsall. Plainreport, seal and localcommit. No sourcesplitrewrite/lexicon/LM/
GPU/Azure/install/contact/publication/reset. No followupsource/caprescue here.
