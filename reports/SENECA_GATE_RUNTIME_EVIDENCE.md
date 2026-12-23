_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Seneca R01 | Isolated gate and runtime evidence


## Condition 2

The external gate test used the pinned Python 3.12.16 with `-I -B` and copied the unmodified, byte-checked modules to a disposable project-local root. The packet, confirmation, request, return, claim, receipt and complete review were the exact archived bytes. Each case redirected the working directory, ROOT, ARCHIVE and LEDGER to the test area before calling gate alone. All six literal conditions came from the pinned parser. Temporary evidence, input placeholders, registration and grant were marked as test data. No entry.execute call was made. File hooks rejected project access outside the test area after setup, forbidden input opens and writes outside the disposable root. Each case's records were unchanged by the gate, no ledger appeared, and the entire temporary root was removed.

The output record binds the tested module and the exact packet and original. The valid fixture returned its expected object and registration digest. Each independent negative failed inside the corresponding assertion of entry.gate.

| Mutation | Frozen entry.py line |
|---|---:|
| Second test registration names this request | 46 |
| Review bytes altered after archive sealing | 55 |
| Wrong original digest in otherwise re-pinned grant | 67 |
| Changed condition in otherwise re-pinned grant | 79 |
| Wrong evidence digest in otherwise re-pinned grant | 83 |


## Condition 4

Runtime manifest, SHA-256 `1783205a3a08cc88b7d47aa2e72b128eb5e4f821011a7a88bdd269448dfd73d5`. The [verifier](../tools/seneca_runtime_evidence.py) built this once and matched it byte-for-byte in two further isolated processes. Each recorded 1,840 files and 46 loaded executable images, including 58 .pyd files and 39 DLLs in the inventory overall. The recorded Python environment and base prefix are the same directory. Paths use root-relative labels. This evidence stays local.

The manifest covers the launchers and interpreter DLLs, the DLLs directory, standard library, all top-level Python and site files, startup hooks, NumPy 2.3.5 and lxml 6.1.1 installations, their wheel entries and native libraries, plus modules loaded in this checker process including system libraries. It includes usable current-tag unoptimized caches because -B prevents writing but can still read them. Other cache variants and unrelated installed packages are excluded. It is a snapshot of the selected interpreter and dependencies, not a full host image. System changes or additional matching cache files can invalidate the snapshot.

