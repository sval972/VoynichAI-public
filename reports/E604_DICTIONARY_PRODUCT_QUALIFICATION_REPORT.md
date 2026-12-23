# E604 — Independent dictionary-product formulation

## Plain-language explanation

**Question.** Earlier manuscript tests rejected several proposed word assignments, but their negative answers came from one search method. Can a differently constructed method reliably check the same kind of question?

**Approach.** We represent the allowed dictionary as a graph that shares repeated word endings. A second program asks whether one consistent letter-to-symbol rule can produce at least one permitted spelling for every observed word. Before trusting it on the manuscript, we tested it on small artificial examples where every possible key can be enumerated.

**Finding.** All 279,885 answers agreed with exhaustive enumeration: 149,948 possible and 129,937 impossible. None remained unanswered. The returned partial keys and their numbers of full extensions also checked out.

**Significance and limits.** We now have a separately constructed formulation for checking the earlier search results. It shares the existing solver core and one mathematical reduction, so it is not a completely independent software stack. These are artificial qualification cases, not a decipherment, language identification, or evidence that this encoding model is historically correct.

**Next step.** Apply the qualified formulation to the saved twelve-word manuscript cases, retaining the original dictionaries, alphabets, spelling alternatives, and all earlier unanswered cases.

## Registered scope and observations

The frozen E598 inputs contain 8,696 models and 279,885 positive-option questions. E604's producer did not read their old answers. The new dictionary-DAG product compiler reuses neither the lazy assignment search nor the per-word cut-table compiler. It explicitly reuses E588's private-unassigned positive-existence argument and the pinned Z3 5.1.0 runtime.

| Input family | Possible | Impossible | Unanswered |
| --- | ---: | ---: | ---: |
| Binary | 145,112 | 125,284 | 0 |
| Extra private-use atom | 4,836 | 4,653 | 0 |
| Total | 149,948 | 129,937 | 0 |

Twelve scientific fixtures passed, including an original 58,806-value domain without enumerating that full domain. The independent auditor imports no graph compiler, solver, or assignment-search module. It checks literal full-key enumeration and all 149,948 positive completion families. P1–P5 and complete coverage passed.

Producer body time was 227.62 seconds; independent audit body time was 53.86 seconds. All three preparation/execution/audit storage guards exited cleanly without storage events. Exact Python/native runtime paths, installed-file hashes, frozen inputs and pre-audit outputs are preserved.

## Interpretation

A POSSIBLE result establishes finite-model existence only. IMPOSSIBLE concerns the supplied vocabulary, codeword bound, common injective rule and specified alternatives. No unique key, globally unambiguous code, word probability, physical glyph segmentation, manuscript reading or language conclusion follows. Resource limits remain UNKNOWN in the implementation; this qualification happened to complete every registered question.

The proof note, protocol, frozen bindings, literal decision batches, runtime provenance and independent audit remain in the project. No native or protected text, new images, network source, GPU or Azure resource was used in E604.
