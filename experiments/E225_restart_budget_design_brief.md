_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E225 prospective design — fixed objective, expanded starts

Not registered or run. Conditional decision after E223 full independent audit. E218/E222 established local-search failures; E221 only compares old endpoints. E223 tests shared information with the old four starts. If pooled controls remain unreliable, test a separately registered search-budget change rather than altering the objective or native data.

Proposed fixed scope: all16POOLED E223 opaque requests (eightnatural/eightshuffled, repeated four key permutations per language), both model arms. Keep E221trigram weights, separate streams, cap100, exact score/tie/endpoint rules, sources, normalization, supplied-language/family/component assumptions and all controls. Newbudget32starts per arm: reuse all four sealed E223 baseline trials and append28independently seeded permutations using SHA256('E225_start|'+request_id+'|'+n), n4..31. No true-key hint, warm start, output-selected seed or score tuning. Saving/reusing the baseline trials is explicit, not a new baseline rerun; the audit should replay them as well.

Expected1024totaltrials/896newsearches across32arms. Mathematical invariant: expanded selected score cannot be lower than four-start baseline. Recovery accuracy need not improve when wrong keys score higher. Prospective gates can require >=90% matchingnatural agreement EACHsource, >=1exact pooledrequest EACH, matching above wrong-language EACH, strict recovery improvement over E223 EACH if its pooled result failed, and all1024trials converged. Preserve natural/shuffled score-versus-truth categories, exactness, observed-key accuracy and unused-key ambiguity. No native/freshheldout/languageacceptance claim.


Audit partitions must separately replay everytrial with the qualifiedE220kernel and independently score everyaccepted point plus all253finalneighbors (259072neighborchecks total), then independently rederive seeds/selection/metrics/gates. Sharedprimitive limits disclosed. Parent aggregation only after ALLeight primary/audit guards succeed. Noise/source/controlrequests preserved. Expected10–30minutes perphase using eightcores, <1GBRAM/<150MBstorage; notify user before extendedrun. Newphysicalerror stops allactive guardedworkers. NoGPU/Azure/reset/native/CAL/FINAL/publication/contact. Fullplainlanguage report/localcommits.

The final protocol, seed rule, allgates, source eligibility, interface fixtures and code need to be frozen and committed AFTER reviewing E223, before any E225 expanded-key outcome. This brief supplies no scientific result or authorization for silent revisions to old experiments.
