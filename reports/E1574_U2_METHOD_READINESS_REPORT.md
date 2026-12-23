_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1574 — U2 operations clarified; a reproducible generator is still not ready

## Plain-language account

**Question.** Does the authorised method-source exception supply enough rules to implement and test the proposed U2 writing process faithfully? **Approach.** Read only the links from the previously captured landing page, then retrieve the explicitly linked repository and its method narrative. Assess the U2 section without running downloaded code or opening manuscript data. **Finding.** The narrative provides actual pseudocode for the main loop. It explains how recent-word copying, mutation and global/section word pools are combined. Essential helper rules and a complete parameter configuration remain unspecified in the assessed material, and the permitted pages do not directly link those helper files. The frozen readiness decision is **NOT_READY**. **Why it matters.** The mechanism is now more clearly defined, but filling its gaps with our own choices would test a different model. **Limitations.** This is a bounded documentary result, not a failed manuscript test or evidence that the full repository lacks working code. Published statistics, examples and meaning claims were not verified. No decipherment or intermediate breakthrough. **Next step.** A future study would need the exact documented helper definitions and configuration before implementation; no new source or experiment is opened here. The user requested completion, a local commit and a stop.

## What the permitted method actually specifies

The [repository overview](https://github.com/Whitehatnetizen/voynich-investigation) explicitly links the [method narrative](https://github.com/whitehatnetizen/voynich-investigation/blob/main/STORY.md#step-9-can-one-mechanical-generator-reproduce-everything). Its U2 pseudocode first creates a length-controlled pool, partitions it into section pools, and emits a supplied number of tokens per section. Each section starts with an empty recent-word buffer. After two words, a copy move chooses a donor from the last W words and mutates it; otherwise a fresh word is drawn from the global or current-section pool.

An exact consequence of the shown control flow is that `overlap` is a CONDITIONAL probability after the copy branch has failed. With at least two buffered words, move probabilities are p_copy, (1-p_copy)*overlap and (1-p_copy)*(1-overlap). For the first two words, copying is unavailable and global/section probabilities are overlap and 1-overlap. This is a logical interpretation of source pseudocode, not an empirical manuscript finding or an implemented author program. The copy buffer resets by section, not by a documented manuscript-line rule.

## Completeness decision

| Required part | Source-bound finding | Remaining dependency |
| --- | --- | --- |
| Alphabet/word model | Glyph-level Markov source named | Exact alphabet, fitting/conditioning/backoff not specified here |
| Initial stock | Length-controlled pool created once | `gen_lenlock`, empirical length input and rejection rules |
| Section pools | Derived from common pool | `split_by_frequency` and actual allocation/multiplicities |
| Copy donor | Last W current-section words, uniform choice | Positive W and complete parameter configuration |
| Mutation | Last one or two glyphs regenerated, in prose | `mutate` definition, choices, legality and stopping |
| Fresh draws | Global or section pool | `draw` weights, duplicates and empty-pool handling |
| Output count | Supplied section sizes determine loop count | Full input configuration and word-construction termination |

The narrative names `scripts/generation_tournament.py`, but that filename is not an explicit helper-file hyperlink in either consumed page's link inventory. The repository's scripts-directory link is not permission to crawl that directory or infer file URLs. The remaining literal raw link points back to STORY itself; it was not fetched merely to repeat the narrative in another format. The third permitted GET is retired unused. No claim is made that helper code is absent elsewhere, impossible to obtain, or scientifically refuted.

The later U3/split-word extension and its claimed outcomes occur in the selected narrative, but are not silently substituted for U2. All numerical claims, source manuscript examples, illustrated-label conclusions and proposed semantic interpretations remain quarantined documentary claims. They are not our native targets, stock, features, evaluation results or physical evidence.

## Provenance, verification and closure

Actual new human grant: call_b221006942414200b20859de19f3ec76:0, plus the direct instruction authorising proposal605cbba689 and asking to finish/commit/stop. Earlier E1562 outcomes and closures are preserved. The fresh URL/SHA histories returned UNKNOWN_IN_INDEX_COVERAGE; manual authored-history reconciliation identified the known landing/work and the exact new exception. UNKNOWN is not first use or independence.

One byte-read of the old landing reproduced its SHAe586fa112c12f0d2d60babb6787523fcbb273d248d18da3f9970fafe17e8f84d and extracted19href entries ONLY. No old visible body or anchor labels were exported or reassessed. It is closed again. Two verified-TLS original GETs succeeded without redirect/retry, both after committed exact-URL registrations:

| Capture | Bytes / SHA256 | Selected words | Freeze |
| --- | --- | ---: | --- |
| Repository |261463 / `2c6cae0b50fbf2a41b5e88091b891ad7a64ef1514289a7a0d608609857ebecf1`|1056|579b579f57|
| STORY |409052 / `8f133957a9a0f89e0afb503872daa4b344b82eb1ab82cebba4cd37c20e0f3e77`|3230|e2bef97c6c|


Verification PASS checks exact frozen registrations, URL/status/hash identities, excerpt counts/caps, all19href rows, no explicit helper-code links, and source/action accounting from newly owned records. No second cached-source read or network verification request. It verifies capture/provenance, not the author's statistical claims or scientific sufficiency. Source-free wrapper/capture checks passed before their respective accesses.

Two operational issues are retained. A commit whitespace guard stopped before GET2 because the unmodified rendered excerpt has trailing blank lines; a narrowly scoped source-excerpt attribute preserves those bytes while leaving code checks enabled. A supplementary code snapshot underwent Windows newline conversion; final verification detected the SHA mismatch. The original snapshot/failure are retained and an additive exact copy from the already frozen Git commit verifies the original source hash. No source/excerpt bytes, scientific gate, GET or assessment were retried or altered to repair either issue.

All remaining href/body/helper/source actions CLOSED0; one unused GET retired. No search, directory/API crawl, guessed URL, installed dependency, external code execution, manuscript frame/raw/derived data, protected text, image, publication, push, researcher contact or cloud action. No native generator or follow-up experiment was launched. Account check27%weekly used/73%remaining; secondary/five-hour unavailable. Stop is the user's instruction, not the allowance threshold or completion of decipherment.
