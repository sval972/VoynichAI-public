_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E400 — Verified medieval source bytes and decoder qualification

## Outcome


The source is **35,503,947 bytes**, SHA-256 **ef51fcda937787e1d17b749d78c7d3200051ad8c765d62792197514b8544da5b**. The provider's linked file digest matches this byte hash, and its origin repository revision matches frozen **e11965909ba89dea89476f665fc4d8541b0bf7a1**. Xet storage identifiers were not substituted for a file digest. [Primary source route](https://huggingface.co/datasets/CATMuS/medieval/blob/main/train/L-Cas.C-13.S-Sem.Paris__BnF__esp__480.H-84129.Part-0.parquet).

The PyArrow **20.0.0** ordinary CPython 3.13 Windows wheel is **25,653,219 bytes**, SHA-256 **30b3051b7975801c1e1d387e17c588d8ab05ced9b1e14eec57915f79869b5031**, exactly matching its official PyPI release metadata. It was installed with no index, dependencies or source build into a new project-local target; existing runtimes remain preserved. The independent audit rehashed **771 installed files**. A read-only escalated size check found **80,540,246 installed bytes**; a default-sandbox empty enumeration was not misreported as zero. This is retained size, not a measured peak. [Official release](https://pypi.org/project/pyarrow/20.0.0/).

## Structure and qualification

The Parquet footer reports **80 rows in one row group and twelve fields**: text, im, language, century, region, script_type, shelfmark, verse, genre, project, line_type and gen_split. The image field contains byte and path subfields. No field values, footer statistics/min-max or key-value contents were inspected. File magic and its **4,085-byte footer length** also passed an independent direct binary check.

Eight metadata/host fixtures pass. A pre-run correction permitting the exact protocol-authorized PyPI metadata path is separately frozen, with the original code, setup failures and an additional refusal fixture retained. Two different synthetic Parquet fixtures demonstrated requested-column projection; neither contained real data. This proves the API mechanism, not a guarantee that the library never internally reads other bytes. Both real-file inspections remain footer/schema only.

Actual network requests: **one public release metadata GET, one wheel GET, one dataset origin GET and one provider-advertised binary redirect GET**. No retry, alternate source, login, agreement, researcher contact or image view. The producer completed in **19.61 seconds**; its storage guard completed in **21.52 seconds**. The independent guard completed in **2.94 seconds**. Both recorded no physical storage events. The advance 2–5 minute estimate was conservative. All declared time and storage planning bounds were met for retained artifacts; peak memory/storage was not measured.

## Limits and next phase

This is a reproducible acquisition and tooling result, not a recognition result. The source directory and gen_split column have not yet been equated. Page identifiers, source-image duplication, exact annotation values and source-role distributions remain unopened or unresolved. Do not claim independent page/writer evaluation from the known shelfmark filename. No language, key, unit map or Voynich decipherment follows.

Next freeze a metadata-only role policy and read only shelfmark/gen_split to retain row-index identities and source roles. Keep all non-TRAIN labels/images closed. A modest TRAIN-only CPU optimization pilot may then be registered; any evaluation requires a separate frozen model and explicit exposure event.

## Plain-language explanation

**Question.** Can we obtain and verify a small real-handwriting collection without seeing its answers too early?

**Approach.** I downloaded the chosen file and a local reader, checked their byte fingerprints, and tested column selection using invented data.

**Findings.** The source download matches the provider's version, size and fingerprint. It contains 80 records, but we have inspected only its file structure.

**Limitations.** No handwriting or answer has been read, so there is no recognition accuracy result yet. Familiar-script recognition remains separate from deciphering Voynich.

**Next step.** Record which rows may be used for development while keeping evaluation answers closed, then begin a small CPU pilot.
