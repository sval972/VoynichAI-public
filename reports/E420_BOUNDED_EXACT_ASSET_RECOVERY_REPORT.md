# E420 — Bounded exact-source recovery: PASS

The same two source identities, filenames, advertised sizes and checksums as E419 were frozen before recovery; only transport timeout/attempt budget and output paths changed. E419's original handshake failure is preserved. No newer model/version/source substitution was accepted.

| Attempt status | Bytes | Local SHA256 | Preserved path |
| --- | ---: | --- | --- |
| verified | 16388487 | 227d10f15a936c2492105b7796a6152647c742f248af117856f417008eadbc9c | models/pretrained_raw/E420/catmus-medieval-1.6.0.mlmodel |
| verified | 4974482 | 5aea2523c3e3a351861854151a90123bd17be6225b9b6401568e9de29206ae15 | data/raw/E420_runtime_sources/kraken-6.0.0-py3-none-any.whl |

2 attempts / 2 HTTP requests; 21362969 received bytes. Producer body63.88seconds; physical guard66.60seconds/clean. Independent audit checks every received byte, final/partial accounting, exact advertised checksum where acquired, original source identity and all frozen bindings. B1PASS; B2/B3/B4 PASS. Procedure verification and complete acquisition remain distinct. No package archive extraction, model import, installation, inference or manual view occurred; existing runtimes/native/protected values unchanged.

Published model MD5 is a limited integrity marker; retained local SHA256 strengthens local version preservation, without proving external authenticity or functionality. The known-reader canary may overlap upstream training and cannot show fresh generalization. No native units, key, sounds, language or meaning established. No GPU/Azure resource required. Next inspect the exact acquired package/model metadata without execution, then separately qualify an isolated runtime.

## Plain-language explanation

**Question.** Can we obtain an established reader while keeping an exact record of what was received?

**Approach.** We kept the original failed connection and allowed a limited recovery, checking file sizes and fingerprints.

**Findings.** Both exact files were acquired and checked.

**Limitations.** A downloaded file is not proof that its software runs or that it reads these lines correctly. Reading known medieval text would still not decipher Voynich.

**Next step.** Inspect the pinned source and qualify an isolated setup before inference.
