# E244 — Broader passages are exactly readable with the known key

2026-10-04. All seven registered gates pass. With the correct modern practice key and matching normalized profile, **all eight natural passages from different source groups are exact**, with or without supplied true length. This establishes a clean known-key baseline for a separately registered hidden-key test. It is not Voynich decipherment or evidence for a historical language.

## Frozen question and scope

E243 selected four different groups per language by a fixed hash rule, excluding every group used in the earlier quartet. Latin groups are22/35/33/29; English entries201/097/184/076. These passages come from one previously exposed development source work per language. They are not fresh heldout sources. Each passage has120target letters and an original natural/shuffled pair at zero and3%boundary loss. No re-encoding, new contexts or source normalization was performed.

The decoder knows the original version2modern codebook/key and loss rate. The two frozen normalized trigram profiles are run in unrestricted and explicitly supplied120-letter length modes:32source cases/128outputs. Model, key and length information are supplied assumptions. There is no language discrimination or unknown-source rejection gate.

## Results

Every zero-loss output is exact; every known truth remains supported; every supplied-length output has120letters. All matching natural-loss passages are exact in both modes. No strict improvement was required when the baseline was already exact.

The table shows edits per480target letters and exact passages per4at3%loss. Matching/other profiles are names of supplied scoring arms, not inferred source labels.

| True source | Text kind | Profile arm | Unrestricted → supplied-length edits | Unrestricted → supplied-length exact |
|---|---|---|---:|---:|
| LA | natural | MATCHING_TRIGRAM | 0 → 0 | 4 → 4 |
| LA | natural | OTHER_LANGUAGE_TRIGRAM | 2 → 0 | 3 → 4 |
| LA | shuffled | MATCHING_TRIGRAM | 0 → 0 | 4 → 4 |
| LA | shuffled | OTHER_LANGUAGE_TRIGRAM | 2 → 2 | 3 → 3 |
| EN | natural | MATCHING_TRIGRAM | 0 → 0 | 4 → 4 |
| EN | natural | OTHER_LANGUAGE_TRIGRAM | 0 → 0 | 4 → 4 |
| EN | shuffled | MATCHING_TRIGRAM | 8 → 2 | 2 → 3 |
| EN | shuffled | OTHER_LANGUAGE_TRIGRAM | 7 → 2 | 2 → 3 |

Supplying length removes two edits for Latin natural passages under the other profile. English natural passages are exact under both profiles already. Thus correct reading remains insufficient to establish language identity. On shuffled English passages, length reduces matching errors8→2and other-profile errors7→2, but neither becomes fully exact. Shuffled Latin is exact under its matching profile and has2errors under the other in either mode. There are no observed length-induced regressions in this broader batch; earlier E242shuffled regressions remain preserved.

These shuffled inputs have known scrambled plaintexts deliberately encoded by the supplied family. They are recovery controls, not unsupported historical material or a semantic rejection test.

## Independent verification and limits

All69overlapping correctness fixtures pass. An independent literal substring/boundary forward calculation verifies all128path counts, summed weights, maximum weights/ties and selected/true-string masses. The auditor independently reconstructs the original book, checks1106normalized rows, source hashes/tokens/roles/groups, all edit distances, pairs and registered gates. Large lexical choices receive128shared qualified graph replays; independent full large lexical extrema remain unqualified.

Guarded primary took1.20min and audit3.02min, with no physical storage events and all prior seals exact. No new native/CAL/FINAL/public-confirmation text, GPU, Azure, reset, publication or researcher contact.

## Next step

Register a hidden-key test on this exact broader natural batch, with supplied length and the unchanged frozen two-profile model. Reuse predetermined old key replicas and starts without selecting passages by new outcomes. Distinguish passage recovery, observed key recovery, possible-parse key agreement and full-key identifiability. The E247finite probability control separately addresses uncertainty and refusal; strict E205native codebook incompatibility is unchanged.

## Plain-language explanation

**Question.** Does the decoder work on different practice passages when we give it the right key?

**Approach.** We used eight passages outside the earlier passage groups, removed some spaces, and compared readings with and without telling the program the true text length. A separate calculation checked the results.

**Findings.** All eight ordinary passages were read exactly with the right key. Supplying length was not needed for those matching-model readings. Scrambled passages sometimes still had errors.

**Limitations.** These are modern practice ciphers from familiar sources, and the key was supplied. A model for the wrong language could also read the ordinary passages correctly, so this does not identify Voynich's language.

**Next step.** Hide the practice keys and test whether the search can find them on this same fixed broader batch.

[Protocol](../experiments/E244_broader_known_key_protocol_v1.md), all results, [independent audit](../results/E244/v1/validation.json).
