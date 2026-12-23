_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E386 — Exact acyclic sequence/partition search qualification

Motivation: E385 passes related printed-letter transfer, but word segmentation remains unqualified. This experiment uses ONLY synthetic directed acyclic interval graphs, no manuscript pixels/text/dictionaries. It does not discover writing direction, character units or a key.

Freeze a graph with nodes 0..N and forward edges (start,end,label), where label is a nonempty string or null for an explicit blank step. Edges are unique full triples; parallel distinct labels remain alternatives. A route goes from 0 to N. Preserve edge provenance and every complete route within the cap; emitted sequence is the ordered list of non-null edge labels, never conflated with its partition. Deterministic edge order by start/end/null-before-label.

Compute exact suffix route counts on the DAG before enumeration. Enumerate at most cap routes in deterministic order. COMPLETE iff exact total<=cap; CENSORED otherwise, even if retained routes share a word. Retained sequence lists are not the full set under censoring. Blank/no-path/censored results always refuse. Acceptance requires COMPLETE, exactly ONE full route and a nonempty sequence. Multiple routes with the same sequence refuse as partition ambiguity; distinct sequences refuse as sequence ambiguity. This strict engineering rule is not calibrated confidence. N=0 has one empty route, refused as blank. Invalid backward/out-of-bound/duplicate edges, invalid labels or caps refuse as input errors, not cleaned.

Q1 exact route sets/counts, distinct ordered sequences and decisions agree with independent brute-force edge-subset chaining on ALL 3-state (absent/a/b) graphs for N=4: 3^10=59049 graphs. Q2 all 4-state (absent/null/a/b) graphs for N=3: 4^6=4096 graphs agree. Q3 explicit cap cases 0,1,total-1,total,total+1 retain the declared deterministic prefix, distinguish exact complete zero from censorship and never accept censored results. Q4 parallel-label, repeated-word/different-partition, epsilon-only, disconnected, N=0, large exact count and input-rejection fixtures pass. No performance result is manuscript evidence.

