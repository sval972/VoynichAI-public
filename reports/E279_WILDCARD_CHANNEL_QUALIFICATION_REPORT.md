_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E279: arbitrary replacement spellings and a finite-lexicon inverse

2026-10-04. Scientific arithmetic and all four registered predictions PASS under independently frozen audit v2. [Protocol](../experiments/E279_wildcard_channel_qualification_protocol.md); validation. No historical or native recovery claim.

## Removing one assumption

The E277 channel supplied specific marker→expansion alternatives. This model instead supplies marker units x/xy and permits each to replace any candidate substring of length1/2. It has four weights, depending on marker/consumption length. Literal identities and the source prior remain known. Every permitted action enters the normalization even when it cannot produce the observed string. It learns length preferences, not spelling-specific expansion values.

A finite-lexicon trie enumerates all candidate originals compatible with an observation without inventing every possible string. The lexicon is closed: a new original outside it is missing, not an open-vocabulary success. Overlapping/composite marker units and literal/marked collisions retain every path. Resource limits raise an explicit incomplete-result exception rather than returning empty support.

## Outcomes and a declared information limit

| Frozen check | Verified result |
|---|---|
| Conditional mass, probability and expected action/opportunity counts |126word/parameter cases;27,190output checks;36,854paths |
| Complete finite-lexicon inverse versus brute-force support |1,365candidate sets agree |
|60latent fitting updates |Penalized objective nondecreasing; improves≥0.001 |
|Whole-marker spelling symmetry |aa/ab/ba/bb have equal likelihood for rawx in all3parameter settings |

Fit uses20observations with exact expected counts totaling1000 under a supplied six-word prior. These are not1000independent sampled observations. It receives no expansion spelling table or generation paths. Natural-log data loss changes from3036.718325 to2590.501476; penalized negative objective changes from3036.718325 to2596.910492. Final parameter change is1.03e-10; no global optimum or exact hidden-parameter claim follows.

For rawx, all same-length originals in this example have the same likelihood because spelling does not enter marked choices. Equal source priors within each length preserve their ties. Thus no single canonical posterior can exceed1/2 under the declared prior; the final maximum is0.337476. This is an exact model-specific symmetry, not a general limit on abbreviation systems. Known context, spelling-specific rules or a different source prior can supply information this model lacks. High support alone would not discover a letter value.

## Independent checks and preserved failure

Twenty-four fixtures cover remaining-length availability, path collisions, marker/literal collisions, composite marker units, equal-spelling blindness, literal anchors, empty originals and explicit resource exceptions. Independent full path enumeration checks every stored probability and expected count, all inverse sets,20exact expected data counts,60likelihood/M-step updates,20posteriors and three symmetry settings. It uses no producer statistics kernel; prior seals remain unchanged.

The original audit failed a sparse-map key assertion: the producer retained an exactly zero expected-count mask reached on dead-end paths, while full enumeration omitted that key. Diagnostic preserves the failing case. Frozen audit v2 omits only exactly zero stored entries before comparing sparse maps. Positive counts, probabilities, primary code/results and tolerances are unchanged; original audit/code/closed log remain. The diagnostic helper's first direct invocation failed module import; its module invocation succeeded, recorded in the amendment. This is not a physical storage failure.


## Plain-language explanation

**Question.** Can we test an abbreviation model without telling it exactly which letters each mark replaces?

**Approach.** I allowed a mark to replace any short stretch of letters and checked every possible short outcome independently. A dictionary search keeps all compatible original words.

**Findings.** The calculations and candidate lists agree. But if a mark replaces a whole word, several originals can be indistinguishable. The program preserves those alternatives instead of presenting one as a discovered reading.

**Limitations.** The test still supplies recognizable ordinary letters, known marks and a language prior. Voynich does not give us those inputs. This model learns only replacement lengths, and a closed dictionary misses new words.

