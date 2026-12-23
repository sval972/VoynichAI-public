# E061 - Published metric on replacement known-language controls

Registered after E060 fidelity verification, before this metric's control outcomes. Inputs exactly E055 selected fitting/query blocks, E057 selected query blocks and unchanged original ProbDist.pm. Both query batches are already exposed adaptive development material, not newly held-out confirmation. No new selection, source, native text, optimization or2016 accuracy/ranking replication claim.

## Sources, serialization and original execution

Reuse8 fitting views,10,000 tokens each. Batch B055 uses the96 E055500-token queries; B057 uses96 E057500-token queries, with all prior roles/disjointness intact. Serialize every sequence as UTF8 whole words joined by one ASCII space plus one final LF, no leading whitespace. Removal regex is empty and pattern threshold0, because named acquisition views already specify transformations. Document this difference from the original CLI's default removal, missing original upstream normalization,380-language UDHR benchmark and Currier Voynich input. Preserve source/view provenance and any >50-character excluded words/IDs; query sizes remain500 before exclusions.

Call unmodified ProbDist::unigram and wordpattern through a separate JSON wrapper using the existing pinned runtime module. Compute original Bhattacharyya array/hash distances only for the union of query/candidate pairs used by the four frozen panels; no extra winner search. Save raw original outputs and every normalized distribution. No original CLI tie/label heuristic is adopted. Source/byte identity and independent reconstruction required.

## Three paths and decomposition

ORIGINAL_PATTERN is primary: original all-length joint decomposition-pattern Bhattacharyya distance. ORIGINAL_FREQUENCY is the other published path: sorted unigram Bhattacharyya distance. LENGTH_ONLY is a diagnostic ablation derived from the retained pattern population. No combined model or selected best panel. PRIMARY, FINAL_FOLDED, ABJAD and LITERAL are unchanged E056 acquisition panels.

For each original pattern pair compute its length-overlap coefficient BC_L=sum_L sqrt(p_L*q_L), D_L=-log(BC_L), and D_cond=-log(BC_joint/BC_L), so D_joint=D_L+D_cond where defined. Retain zero-overlap cases: D_joint infinite if BC_joint0; D_L infinite if BC_L0, in which case D_cond undefined. Do not clip or invent finite values; retain tiny signed numerical deviations within1e-12. Save each length mass, conditional overlap and contribution. No percentage attributed to language or causal mechanism.

Each query/candidate distribution must be nonempty and finite, normalized within1e-12. No per-length floors because the original joint statistic does not condition evaluation on lengths2..6; no unsupported length dropped beyond its original >50 exclusion. Infinity is an explicit distance. Inference receives a candidate-score map without true language; ties are every candidate within absolute1e-12 of the finite minimum. No finite minimum means unscorable. Save raw scores, winners and all ties.

## Calibration and comparisons

For each batch/panel/path, reuse strict16-query LEV calibration: all scorable and uniquely correct; max known nearest +1e-12 < min absent nearest; threshold midpoint when both endpoints finite. Otherwise threshold unavailable and all queries unaccepted. Evaluate once on32 NUM/DEU queries under that rule. Full gate requires32 accepted correct and0 absent-language false accepts. This rule assesses this narrow pilot only; even a pass cannot authorize native identification. No threshold/metric/view adjustment after outcomes.

Report all24 configurations, coverage, correct/accepted/confusion counts and per-language/book results. Compare ORIGINAL_PATTERN and LENGTH_ONLY query predictions by equality/difference, separately for each batch/panel/role; report tied/unknown outcomes explicitly. Decomposition is an arithmetic explanation, not a claim that equal rankings imply all information is length. Preserve ORIGINAL_FREQUENCY separately. Native interpretation remains blocked pending broader sources/languages and actual decoding evidence.

## Verification and operations

Independent Python exact count distributions from frozen words, high-precision Decimal square roots/logarithms for every used pair (>=40digits), and independent calibration/rank decisions must agree within1e-12. Check all selected input hashes, source blobs, serialization, long exclusions, pair coverage and algebraic identities. Scientific tests cover finite/infinite/tied inference, epsilon boundary, conditional-overlap decomposition and unavailable thresholds. All artifacts/caches in project; <=50MB, local CPU expected under2minutes, subprocess<=60seconds with saved output/stop record. No GPU/Azure/new package. Close metric variants after this audit; next interpretation must preserve source and adaptive limitations.
