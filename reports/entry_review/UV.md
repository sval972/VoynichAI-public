# U–V | What must survive adjudication?

22 December 2026 · Neutral invented records only. No candidate in the [source review](RST.md) documented all the necessary original fields.

## U · A transportable example

[Implementation and fixtures](../../tools/entry_schema.py). UTF-8 JSON schema 1 carries one complete line per object. The example has no external data adapter. The tests create all fields in memory and round-trip the validated bytes.

|Field|Required meaning|
|---|---|
|anchor|Collection, book, sheet, face, image version and SHA-256, full line bounds, line ID and original order. Same across all events. An altered crop, split, image or order fails.|
|distinct, prior_access, overlap, training, rights|Positive custodian evidence of distinct first entries, no cross-access, attested overlap, no prior training and allowed use. Inventions state these conditions. A real attestation would require verification outside the record. No names or identifiers of people.|
|entries|Exactly two original events with version key, time, literal policy, no parent and no help. No normalized-only, inferred, assisted or consensus-derived substitute.|
|data|Literal Unicode including abbreviations. Digest of canonical JSON string, zero-based Unicode code-point indices of each whitespace and each doubtful character in the exact stored stream. No case folding, composition or space collapsing. Separate consecutive spaces, a combining mark and a tab survive.|
|changes|Ordered, separately identified corrections referencing a previous event and its exposure. Reject missing, future or competing parents. No overwrites.|
|resolution|A later comparison explicitly linked to both original versions. In this example the reviewer sees both, every row is reviewed and the result is a separate entry. This field cannot serve as a blind reference.|

One valid record passed and 25 adverse items in the loss table were rejected. These include five different line-identity or extent failures, four derived or assisted entries, three missing independence conditions, two duplicate or conflicting line histories and eleven other failures covering version, parents, resolution, missing pair, offsets, line break, whitespace, altered bytes, rules, abbreviation loss and fork. A duplicate JSON key fails separately. The checksum detects divergence from a preserved original digest. Self-consistently reissuing a false source cannot be detected without an independent original or manifest. The declared record is an example of required evidence, not an ingest service.

## V · What three binary readings can show

[Exact enumeration](../../tools/entry_identification.py). The true bit is fair. The first two readings A and B have independent flips of probability .10 unless difficulty varies. A separate blind reading R has error .05. The table shows saved triples (A,B,resolution) as counts per 4,000, with the last columns giving agreement and the true error of the saved resolution.

|Law|000|001|010|011|100|101|110|111|A=B|Wrong|
|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Independent R|1540|100|180|180|180|180|100|1540|82%|5%|
|Shared difficulty|1580|100|160|160|160|160|100|1580|84%|5%|
|Only disputed bits reviewed|1640|0|180|180|180|180|0|1640|82%|1.9%|
|Always inherit A|1640|0|360|0|0|360|0|1640|82%|10%|

Difficulty assigns probability half to perfect entry and half to independent conditional errors .20, .20, .10. Average the products of the three conditional bit probabilities over difficulty and both truths. Dispute-only review takes A on agreement and R otherwise. Both initial readings are wrong together with probability .01, and R errs on .05 of the .18 disputed cases. Thus a 1.9% error hides .01/.019 of errors in untouched agreements. Inheritance instead always uses A. Every consensus marginal is 50/50. Even a fixed balanced final file can be produced by two identical copied inputs or by two opposed inputs followed by choosing A on every dispute.

### Sharp bounds and independent checks

Of N items, let K agree initially. Suppose a perfect outside check settles all N−K disputes, A is wrong on a of them, and an additional m agreements are checked, finding j shared mistakes. The total shared errors can range from j to j+K−m, since every unverified agreement could be right or wrong. Add a for A's total errors or N−K−a for B's. For a saved consensus that retained the original agreements and corrected all disputes the rate lies in [j/N,(j+K−m)/N]. If checked agreements are corrected too it lies in [0,(K−m)/N]. With m=0 verified disputes alone leave [0,K/N]. A known number of residual dispute errors adds to both endpoints. Without a trustworthy audit even disputed truth is unknown.

Under simple random sampling without replacement of m of K agreements and J truly wrong, the probability of j is choose(J,j) choose(K−J,m−j) / choose(K,m). Then Kj/m estimates J without bias for m>0. This is a sampling model, not a deterministic tightening beyond observed labels. Inventions verify attainable bounds through N=5 and the sampling law through K=9. A reviewer seeing earlier work, partial selection by difficulty or a common error process can defeat reference assumptions.

Independent positively oriented symmetric errors would imply pairwise signed agreements cᵢⱼ=(1−2eᵢ)(1−2eⱼ). Three nonzero compatible correlations would identify each reliability by a positive square root of cᵢⱼcᵢₖ/cⱼₖ. This relies on conditional independence and symmetric, stable error rates. Given unrestricted errors, flipping the latent truth while keeping all three observations fixed changes true error with no observable change. None of these are estimates for IT or ZL.

Read-only invention checks from root are `python -I -B -S tools/entry_schema.py` and `python -I -B -S tools/entry_identification.py`.
