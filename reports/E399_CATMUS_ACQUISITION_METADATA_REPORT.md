# E399 — CATMuS selected-file metadata readiness

## Results

**M1 PASS, M2 READY_AS_STATED, M3 UNKNOWN, M4 PASS.** Two registered metadata GETs preserved the exact selected source route and revision. No binary dataset, labels, images or model were opened. The metadata parser was designed after inspection of these metadata; this is an auditable extraction check, not a blind discovery.

The README route returned HTTP 307, with repository revision **e11965909ba89dea89476f665fc4d8541b0bf7a1** in its public header and redirect. It was not followed: the 243-byte response is preserved. The selected file's public HTML returned HTTP 200, **148,434 bytes**, independently matching the same revision. Its attributes advertise:

- TRAIN filename: `L-Cas.C-13.S-Sem.Paris__BnF__esp__480.H-84129.Part-0.parquet`.
- Exact file size: **35,503,947 bytes**.
- A public download route with authentication flag false.
- File content hash: **UNKNOWN** in these metadata; a repository revision is not a binary SHA-256.

[Selected primary file page](https://huggingface.co/datasets/CATMuS/medieval/blob/main/train/L-Cas.C-13.S-Sem.Paris__BnF__esp__480.H-84129.Part-0.parquet). The web click failed with an internal error; the separately registered ordinary metadata GET succeeded. All responses remain retained. Neither is a physical disk fault, and both storage guards were clean.

Seven parser fixtures cover valid metadata, missing fields, contradictory revisions/sizes, foreign download URLs, required authentication and exclusion of a non-main branch. Independently checked source strings and raw hashes match the extraction. Missing or contradictory fields refuse readiness; arbitrary source text is never executed.

**New package summary.** Apache Arrow's PyPI release page lists a PyArrow 20.0.0 wheel for ordinary CPython 3.13 on Windows x86-64. The package is absent from the available local runtimes. No installation occurred. The official Parquet documentation page was accessible, but its returned body was truncated, so selective column access is not claimed demonstrated or fully reviewed here.

[Official package release](https://pypi.org/project/pyarrow/20.0.0/), [official versioned documentation](https://arrow.apache.org/docs/20.0/python/parquet.html). The candidate is pinned for reproducibility, with no assertion that it is the latest version. A future local wheel acquisition must preserve the official wheel and checksum and leave existing runtimes unchanged.

Actual budget: **one web click, two web opens, two ordinary metadata GETs, zero dataset downloads/views/label reads**. Metadata bodies are below the 2 MiB cap. Public source size is not an actual acquired file size until independently checked. No cookies, credentials, signup, contact or cloud resources were used.

## Next step

Register an acquisition-only phase that preserves this exact advertised TRAIN binary and an official pinned decoder wheel, verifies the source revision and byte size, and reads only the Parquet footer/schema. Demonstrate selective access on a synthetic fixture before any dataset column access. No real text or image columns may be read before a separately frozen split/exposure policy. Preserve partial responses and failures without changing the selected manuscript.

## Plain-language explanation

**Question.** Can we safely obtain the selected small handwriting file while keeping test material unopened?

**Approach.** I preserved the provider's file metadata and checked that it points to the same source version as its documentation.

**Findings.** A public route, exact size and repository version are documented. We still need the actual file and a local Parquet reader.

**Limitations.** We have not looked at its handwriting or text. Source metadata alone does not prove what the file contains or that recognition will work.

**Next step.** Acquire and verify the bytes, inspect only the file structure, then freeze which material can be used for development before reading any labels.
