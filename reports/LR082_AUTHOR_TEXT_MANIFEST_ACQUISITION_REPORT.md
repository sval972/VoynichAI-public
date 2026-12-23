# LR082: three original author text manifests preserved

## Plain-language explanation

**Question.** Can we obtain the newer Copiale project's exact answer-line files
so we can check their relationship to the older source ourselves?

**Approach.** Follow each author's file to its own Raw link. Download only the
three text files, preserving all response bytes, addresses and checksums.
Check byte/line framing without changing text or deciding what its labels mean.

**Findings.** All three files were acquired successfully. Their physical line
counts agree with the authors'1269/175/370split sizes, totaling1814rows. This
establishes local source availability, not yet agreement with our older answer.

**Limitations.** The source route follows mutable main, without a pinned commit.
Checksums identify this acquired version. The authors'valid/testnames are source
labels; all three are exposed development answers for this project. Clean target
semantics, source accuracy, independent split groups and exact correspondence
remain unverified. No images or trained model were acquired.

**Next step.** Register and test a lossless identifier parser, then compare
page-line IDs and literal answer text against the frozen older source. Preserve
every missing, duplicate or changed row. Do not repair a source to force agreement.

## Exact acquired sources

|Source label|Bytes|Physical lines|SHA256|
|---|---:|---:|---|
|train|64812|1269|`2cab4da990e093283beea5624ce4231df782769505aa615927ab5c52e5b0c3d2`|
|valid|8875|175|`2567835000f1b47d39c2ad9033cdde3f57000af6f1c04ba27402a4ed12c17890`|
|test|19757|370|`67111551bffedc30e1d955dee9bdb0b8e8cc4663468734576d70d8d416b82d54`|

Each raw request follows the source GitHub302redirect to raw.githubusercontent.com
and receives200. All six hop bodies, including empty redirect bodies, remain
preserved. All text decodes and round-trips UTF8. The framing ledger records
BOM/CR/NUL/final-LFand per-line TABcounts without stripping or rewriting bytes.
Byte totals and line-delimiter counts are independently crosschecked. This is
format inspection only; no scientific identifier/answer equivalence was tested.

The original metadata cap6was prospectively amended to8after the web tool
omitted the valid/test Raw controls in short representations. Exactly7metadata
opens/clicks were used. Their Raw metadata views had cache misses, retained;
separately bounded raw HTTPrequests succeeded. No source/path substitution or
scientific outcome-based amendment. Unused eighth metadata slot is closed.

All three logical raw requests are complete, with no retry. Prior-session
preHTTPnetwork restrictions justified a permission-reviewed first delivery;
no new failed ordinary-network attempt was manufactured. Three-MiBtotal,
one-MiB/file,30stimeout and primary-host redirect bounds were respected.
All original bytes are explicitly included in this checkpoint's artifact/Git
retention list. The old2011sources remain unchanged.

AuthorMITmetadata from LR081does not settle item-level rights or source accuracy.
No redistribution claim. No native/protected exposure, image request, decoder,
training, package/install, GPU/Azure, contact/publication or reset. The short
CPU/download stages finished with clean physical storage guards.

[Author train source](https://github.com/leitro/Decipher-from-Pixels-Copiale/blob/main/copiale_gt/train.gt),
[valid](https://github.com/leitro/Decipher-from-Pixels-Copiale/blob/main/copiale_gt/valid.gt),
[test](https://github.com/leitro/Decipher-from-Pixels-Copiale/blob/main/copiale_gt/test.gt),
[scope](../literature/notes/LR082_copiale_raw_manifest_scope.md),
framing ledger.
