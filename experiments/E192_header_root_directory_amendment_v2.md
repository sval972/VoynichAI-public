_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E192 — Registered version2 root-directory header amendment


Version2 changes only the read-only header policy: permit the exact raw name `/` iff directory type5 and size0. Its logical name is still empty after directory trailing-slash removal, raw name `/` retained. Continue rejecting empty regular names, all other absolute names (including absolute directories), parent components, backslashes, colons, links, extensions and unsupported numbers/types. This is no extraction authorization. Reuse exact acquired bytes, no redownload/source substitution. All payloads remain QUARANTINED_UNPARSED; headers and byte hashes only. Bounds/checksums/terminators/ASCII/USTAR policy unchanged.


Short CPU work, under20MB; storage guard unchanged, stop new storage faults. Report original failure and explicit amendment with plain-language section. E191 remains separately active. Future text role/decoding contract required; no inference that this is the exact Hauer380 subset.
