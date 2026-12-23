# E075 - Five-symbol final-form constraint in known controls, v1

Frozen2026-09-24 before subset enumeration or final-form violation counts. Motivated by the user's final-letter clue and the remaining E072 Hebrew key errors. Diagnostic on previously selected known controls; no native data, cipher solution or language-identification claim.

## Assumption to audit

The HE_FINAL view preserves Unicode final forms U+05DA,U+05DD,U+05DF,U+05E3,U+05E5. Test whether each original normalized word contains at most one occurrence from this set and whether every such occurrence is terminal. Report all exceptions without dropping or normalizing them. Under arbitrary word-internal permutations, the terminal-position rule need not survive, but the at-most-one count would survive if valid in the source.

## Blind structural enumeration

Use only the E071 encrypted estimation bag counts and alphabet size for each of the four PRIMARY views. A candidate set has exactly five distinct cipher symbols, all observed in estimation, and every estimation word contains at most one occurrence from the set, counting repeated occurrences of a single symbol too. Enumerate every feasible set in ascending-index order. Symbols repeated within any word are ineligible; symbols that co-occur form conflict edges. Production may use graph backtracking, but verification must check an independent exhaustive combination enumeration over all eligible symbols and independently reconstruct eligibility/edges.

Run the same five-symbol question for Arabic, English and Latin. Do not treat the existence of a set as evidence of Hebrew. Five is prior information about this specific modern Hebrew script, not an inferred property of Voynich. No alternate cardinality, threshold relaxation, removal of rare words or support tuning is allowed. Zero sets is a valid result. Duplicate cipher bags retain occurrence weights for reporting, but feasibility is an exact constraint.

Save and hash estimation candidate sets before evaluating them on the two already exposed E071/E072 evaluation intervals. This ordering is provenance discipline, not a claim of untouched validation. For every candidate, report violating occurrences, violating bag types and missing members in each stage. Do not select a final set using evaluation results. Report counts of estimation-feasible sets surviving each interval and both, alongside total sets and symbol support.

## Truth and decoder comparison

After blind enumeration, derive the actual Hebrew final cipher-symbol set using its known synthetic truth key. Compare exact set membership/uniqueness and violations. Also derive sets implied by all eight frozen E071/E072 Hebrew final search keys, plus a label for the previously selected keys. Check all without repair. This is a necessary-condition diagnostic only: satisfying a final-set constraint cannot recover the other letter identities, word order or meaning. No other language's alphabet is assigned artificial final characters; its feasible subsets are structural false-match controls.

## Operations and verification

CPU target under3minutes, output<30MB; no GPU/Azure. Freeze all input/source hashes. Scientific tests cover repeated-symbol exclusion, pair conflicts, absent members, exact cardinality, deterministic enumeration, count-weighted violations and order invariance. Independently reconstruct every candidate and every violation, source positional exceptions, implied-key subsets and prior seals. Every report includes plain language and separates observed constraints from historical inference. Any search enforcing this constraint needs a separate registered study and new evaluation interval.
