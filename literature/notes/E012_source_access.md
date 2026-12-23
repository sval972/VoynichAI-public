_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# E012 primary-source access ledger


Followed the [official Menota archive](https://www.menota.org/EN_forside.xhtml) to its [institutional catalogue](https://clarino.uib.no/menota/catalogue/menota). The catalogue is a JavaScript application. Two attempts to use the installed computer-use browser ended with the trusted Node process exiting; no usable browser state was obtained. Retrieved the catalogue's linked public application JavaScript and inspected it as text, without executing downloaded code. Its normal anonymous catalogue/download calls use the public `https://clarino.uib.no/korpuskel-api/rest` endpoint with `session-id=null` and `no-login=true`. No credentials, authentication bypass or protected source was involved.

Requested `list-catalogue-documents` for corpus `menota`, `doc-filter=242`, start 0/end 9; the returned source is AM-242-fol. Requested its normal `download-document` command. The exact JSON response is preserved. The XML is the UTF-8 encoding of its `data` field, matching the application's download construction; this is not a claim of byte identity to an unseen server-side file. Full URLs, resolved URLs, retrieval times, hashes and sizes are in `data/metadata/E012_source_manifest.json`; bounded attempts and the one welcome-page connection reset/retry are in `logs/E012_acquisition.jsonl`.


The source names a Menota entity file. Acquired only that explicitly named primary definition file and resolved it offline through a URL whitelist. Its internal date is 2025-12-10, newer than the 2016 edition. Pinning makes current decoding reproducible; it does not establish the entity definitions in use in 2016. Eight documentary/schema files and one corpus response were downloaded, within the frozen caps. The extracted XML is a derivative, not another network corpus download. No archive crawl, new package, GPU or Azure resource.

Dating is source-reported circa 1350; the header also describes younger paper leaves. Its recto pagination is not an independent physical-folio grouping, and all leaves must not be assigned the same date. Facsimile here is an editorial text level, not a photograph. Diplomatic readings can change allography as well as expand abbreviations. These facts limit any historical mechanism claim.

All downloaded bytes and complete derived readings stay in the ignored local source/processed folders. Versioned metadata contains provenance, anchors, hashes and inventories. No external publication occurred. No Voynich validation/test computation or new historical-Voynich statistical comparison occurred in this audit.
