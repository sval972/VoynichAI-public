# E012 parser scope v2: comment origin repair

Same source, alternatives, physical-cursor policy and structural flags as the preserved v1 scope. No new source acquisition or numerical text comparison.

Independent verification of v1 detected that the external DTD parser inherited the manuscript comment callback. Its documentation comments were therefore assigned manuscript-relative byte positions. This affects the comment inventory, not the intended word/reading/cursor extraction. V1 is retained with a failure marker and its changed code snapshots in results/E012/failed_v1_code; it must not be treated as a validated source inventory.

V2 prevents external entity-definition comments from entering the corpus-comment inventory. The entity file remains fully preserved, hashed and explicitly listed as the only external input. A new regression test checks comment provenance and byte position. All 97 scientific tests pass before inventory. V2 uses fresh results/E012/v2 and data/processed/E012/v2 directories; verification must additionally compare every uncompressed word and milestone record with v1 to establish the repair's scope. No earlier output is overwritten or silently removed.

The separate verifier was also made aware that entity definitions may contain literal letters plus numeric references, that comments/CDATA do not resolve entity spellings, and that XML's five predefined entities are omitted from Expat declaration callbacks. These are independent verifier-format fixes, not alternate corpus readings or outcome-driven exclusions.
