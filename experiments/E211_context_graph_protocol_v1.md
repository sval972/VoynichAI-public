_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E211 — Exact context-weighted variable-length reading qualification

2026-10-04. Source-free mathematical qualification following E204/LR010. No native, historical image, language corpus, CAL/FINAL or published worked-example input. Register/localcommit before the generated exhaustive grid.

Question: can a variable-length reading graph preserve ambiguity while applying exact positive context weights, without confusing a best parsing with the most probable aggregated plaintext? This is a required qualification before a separately registered known-key natural-source test.

Freeze ContextReadingGraph literal token-list input: remaining ciphertext spaces are mandatory matching barriers, but plaintext character context continues across them. E204 literal codebook checking/duplicate-label removal unchanged. Start and character-transition weights must be complete strictly positive int/Fraction values; no floating scores, normalization or retokenization. Path score is the product of start/transition factors for emitted labels. Retain exact total weight/path count, best-path score/count, lexical extremes among all best paths, selected lexical-minimum best path stream, and aggregated mass of that selected stream divided by total. This defines an artificial conditional distribution over unrestricted parsings, NOT the original finite-card encoder likelihood, a calibrated semantic confidence, maximum aggregated-plaintext decoding or translation. Unknown graphs return no guess; empty list has one empty path.

Fixed book x->{a,b}, y->{b}, xx->{aa,b}, xy->{ab}. All127 binary strings through length6 (empty represented by[]), plus all196 ordered pairs of nonempty binary strings through length3, across three fixed rational profiles =969 grid cases. Uniform; a-favored start(2,1/2), transitions(aa3/2,ab1/3,ba2/5,bb5/4); b-favored start(1/2,2), transitions(aa5/4,ab2/5,ba1/3,bb3/2). Independently enumerate every full reading by direct literal codebook matching, never production edges/DP; aggregate by stream, compute exact weights/ties/extrema/counts/selected mass. Save every result/exhaustive path total, compare all fields exactly. All26fixtures run again in audit.

Two uniform long x queries100/500: independently use C(n)=2C(n-1)+2C(n-2), C0=1,C1=2 for total paths and Fibonacci(n+1) for all-a selected-stream mass; exact extrema a^n/b^n and best-path weight1. Check integer counts exceed2^64.

Six registered necessary predicates: all969 oracle matches; all uniform cases total weight=path count; all generated supported graphs retain positive selected mass <=total; token barrier forbids xx code across separate x tokens; weighted fixture explicitly distinguishes maximum path from aggregated plaintext mode (selected b has mass3/7 while aa has4/7); both long exact recurrence checks. No selected favorable metric or outcome-driven score change. Predictions qualify arithmetic, not expected empirical recovery.

