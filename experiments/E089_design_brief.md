# E089 design brief — Fitting breadth and formulaic overlap

Register an explicitly exploratory diagnostic on the already exposed E088 queries. Compare one fixed20,000-word group-balanced fitting selection with E088 first-prefix fitting, using the same E087 fit-only pool and unchanged decoder. Select round-robin prefixes across all fitting groups without duplication; return selected tokens to original order for context and preserve gap resets. No new query selection or parameter tuning.

Audit exact contiguous3/5/10-word overlap between query and each fitting selection, respecting paragraphs, excluded gaps and32-word segmentation. Measure both windows and union of covered token IDs, never treating overlapping windows as independent observations. Report every source-group result. No semantic near-duplicate threshold or manual passage removal based on desired outcome.

New fitting breadth and repeated phrase evidence may explain some domain-control behavior. These are methods diagnostics on reused queries, not confirmation. Keep calibration groups and native holdouts closed. Do not widen vocabularies or normalize additional letters in response to results.
