# E1031 prospective clarification — which literals are distinct

22 October 2026, before qualification, freeze, launch or actual source request.
Preserve the original protocol and preregistration unchanged.

The primary rule says exactly one distinct eligible **resolved URL literal**.
The later sentence 'Different href literals remain different' was imprecise.
It refers to different resolved URL strings, not different raw HTML attribute
spellings that standard urljoin/entity decoding resolves to the same string.
For example, a relative href and its exact absolute equivalent count as one
resolved target, while both raw attributes and both candidate rows are retained.
No further percent decoding, host/path spelling equivalence, port normalization,
redirect resolution or other canonicalization is introduced. Two different
resolved strings still count as two, even if they might identify the same object.

This clarifies the original exactly-one-resolved-literal predicate, not its
forecast or eligibility conditions. No actual source HTML has been fetched or
processed and no actual candidate/result is known. Owned examples cannot supply
provider identity or source evidence. All request/data/holdout/preservation
boundaries remain unchanged; no linked request or automatic followup.
