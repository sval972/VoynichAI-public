# E401 — Metadata-only source-role allocation

## Outcome

**P1/P4 PASS, P2 READY, P3 documented manuscript grouping with page/writer independence UNKNOWN.** Only shelfmark and gen_split were read, twice independently. No text, image field, other row values, native data or model was opened.

The exact 80-row file in the provider's TRAIN directory contains **70 literal train, 5 literal dev and 5 literal test rows** in its gen_split column. Under the frozen mapping these are **70 TRAIN, 5 VAL and 5 FINAL**. All rows have one literal shelfmark group. The directory and column are therefore distinct; treating the entire file as training would defeat our protected-role policy. This is a partition-accounting observation, not a text statistical result.

All 80 rows retain immutable source-hash/position identities and unchanged source metadata. The first **32 eligible TRAIN rows in original order** are fixed for a separately registered pilot; no handwriting or answer informed their selection. Seven fail-closed fixtures and independent direct role branching match every allocation. Unknown roles, case variants and missing grouping cannot enter TRAIN.

The producer and independent storage guards completed in **2.97 and 2.96 seconds**, with no events or stop reason. Exact source hash and previous raw files remain unchanged. No new requests or downloads were made.

## Exposure and evaluation limits

The ten protected rows' labels/images remain unopened in this experiment. No page IDs or writer distinctions have been established; later evaluation on these rows would concern held-out lines from this selected source, not unseen writers/manuscripts. The other 38 TRAIN rows were not selected for the first pilot and retain TRAIN status, rather than being silently reclassified as independent evaluation.

Any subsequent Parquet label/image extraction must select the frozen TRAIN indices before materializing research values. Since this source has one mixed row group, a column decoder may internally process buffers containing protected slots; such technical processing must be recorded honestly and must never expose protected values to features, alphabet design, reports or fitting. No pristine-byte-decoding claim should be made. A frozen model and documented evaluation event are required before inspecting or reporting protected answers.

Next register a TRAIN-only CPU pilot with a fixed small architecture, unchanged raw Unicode transcription, all nominal cases and CTC feasibility recorded. Distinguish training optimization from recognition evaluation. No Voynich unit/key, language or meaning follows from this setup.

## Plain-language explanation

**Question.** Which records can the model learn from without seeing evaluation answers?

**Approach.** I read only the provider's group and split labels, then independently checked the assignment.

**Findings.** A file under the training folder still contains ten protected records. We now have a fixed list of 32 permitted records for a small pilot.

**Limitations.** The handwriting and text are still unseen, and this source does not yet support an unseen-writer claim.

**Next step.** Open only the permitted training values under a registered extraction policy, then check whether a small model can optimize on them before any held-out evaluation.
