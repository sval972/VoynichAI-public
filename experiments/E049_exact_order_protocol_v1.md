# E049 v1 - Exact global sorting feasibility

Frozen 2026-09-22 before new native order counts. Motivated by H011a and LR001; no language identification. Hauer-Kondrak already reported nonzero ordering distance in a different Currier corpus. We do not replicate that corpus or refute their arbitrary-anagram solver.

## Model and mathematical prediction

One fixed bijection maps each observed unit to a distinct alphabet member. Every observed word is nondecreasing in a single total order, with unchanged word boundaries and no noise or homophony. For each adjacent unequal pair u,v in a word, require u<v. The model is feasible iff the directed graph of all such edges is acyclic. A cycle is an exact finite impossibility certificate, independent of alphabet labels. Reversing every word reverses every edge and therefore preserves feasibility. No ordering optimization or language vocabulary is necessary.

Within one word, a repeated unit separated by a different unit (ABA as a subsequence) proves impossibility. Equivalently, run-length compression must contain no duplicate unit. Contiguous repetition AAA is allowed. A corpus can fail even if all words individually pass: AB and BA conflict. Test both all words (primary) and the entire individually feasible subset (registered diagnostic), without replacing the primary cohort.

## Data and representations

Use exactly E030 strict-v1 witness_matched training memberships: source-preserving ZL and IT separately. All tokens enter, including first-position words and one-unit words. Fixed panels EVA_CODEPOINT and STA_CANONICAL, with E008 pinned source-specific UnitMap. Check STA against stored E030 units/spans and decode roundtrip. No source correction, uncertainty stripping, extra exclusions, witness merger, learned units or main validation/test statistics. The initial E030 record was inspected only for schema before this freeze; no ordering counts were taken. Record that development exposure.

Preserve source/locus/page/physical group/token index (zero-based), literal token, panel units, and canonical spans. Every occurrence has deterministic ID. Per-word output includes compressed runs, all adjacent strict-edge positions, and first lexicographic (i,j,k) position triple certifying ABA when present. Use earliest i, then earliest j, then earliest k. The output is a mathematical transcription certificate, not an image adjudication.

## Frozen endpoints and output

For each of four source/panel configurations: number of loci, physical groups, tokens, literal types, units, total unit positions, one-unit tokens, individually impossible occurrences/types and their fractions. Per-physical-group records keep denominators and impossible counts. No unregistered filtering by frequency or interpretation.

For each configuration and graph scope ALL and INDIVIDUALLY_FEASIBLE: preserve every strict edge with all occurrence IDs and adjacent positions; alphabet including isolated vertices; deterministic strongly connected components; a deterministic closed directed cycle for each nontrivial component; otherwise one lexicographic topological order. Cycles use a shortest path from the lexicographically smallest component vertex back to itself, with sorted-neighbor BFS. Report graph feasibility, not a significance test. The number of individually impossible tokens is a lower bound on tokens requiring some change under this exact model, not an estimated transcription error rate or an optimal noisy-sort distance. No numerical noise tolerance is introduced.

## Correctness and decision

Before native execution, test sorted words, arbitrary bijective relabeling, reversal, contiguous repeats, ABA/ABAB, conflicting individually feasible words, isolated units, arbitrary multi-character unit IDs and empty-corpus rejection. Exhaustively compare graph feasibility with permutation enumeration on small synthetic alphabets and per-word certificates with exhaustive sorting feasibility. Test source split guard fail-closed. Independently reconstruct native occurrence units/edges/denominators and graph reachability (separate algorithm), verify every certificate and topological order, and ensure all graph-scope exclusions are exactly the per-word failures. Check every previous artifact hash. Save failures without overwriting originals.

A cycle rejects exact global sorting for that fixed representation/cohort. It does not identify Hebrew, reject Hebrew generally, test arbitrary anagrams, establish glyph units, quantify decipherment, or prove a noisy model impossible. If both panels fail, retain both independently; do not merge units to repair them. Freeze any noisy-order extension separately with known positive/negative controls. Local CPU only; target under one minute and <30MB. Stop interpretation on verification failure. Plain-language report and next design required.
