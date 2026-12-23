# E997 — Message-language distinguishability of two frozen control keys

## Plain-language explanation

**Question.** Two different keys fit the same constructed passage. Could any
additional message distinguish these particular keys under the supplied model,
or do they accept exactly the same possible messages?

**Approach.** Keep both complete maps and the entire word-and-joining-rule model
unchanged. Build the accepted message languages in two different ways, compare
their finite automata exactly, and independently check any distinguishing message
by direct word/rule equations. No new key is searched or chosen.

**Findings.** The fixed keys accept different message languages. The shortest lexicographically first distinguishing message has 1 anonymous labels; reference/alternative acceptances are False/True. Both independent algorithms agree, and direct word/rule dynamic programming certifies acceptance and rejection.

**Limitations.** This is one pair in an already exposed constructed control with
supplied language,52literal units,2257word types and1468rules. It says nothing
about native Voynich accuracy, historical units, languages or meanings. A computed
distinguishing message is chosen by the model comparison and is not an independent
observation, reserved passage or semantic anchor. The original41unit message
still accepts under both keys. It has not been reinterpreted or rescued.

Presentation symmetry and accepted-language equality are different questions;
E743/E751claims remain unchanged. This result concerns these maps, not every key,
other grammar, weighted model or historical process. Unweighted duplicate paths
can share an automaton edge; original word/rule provenance remains in complete
numeric macro ledgers. Counts are not probabilities or linguistic quality scores.

**Next step.** If the languages differ, a separately justified, independently
reserved observed passage could in principle distinguish this pair; it is not
automatically supplied by the computed witness. If they coincide, more messages
under this same unweighted model cannot distinguish them, so an independent
physical/semantic constraint would be required. Censors remain unknown. Do not
tune old keys, rules, scores, dictionaries, boundaries, search caps or examples.

## Source, proof and exposure scope

The complete existing minimal E749model and two accepted-key gzip frames were
decoded, including unused ciphertext/budget/witness fields. Analysis uses only
fixed words/rules/alphabet/maps, with the old ciphertext/certificates checked for
preservation. No original provider container, new source passage, native TRAIN,
validation/final body, image or source request. This is not pristine or new
historical evidence; source annotations retain their earlier uncertainty.

Auses prefix/suffix emission indexes, shared-prefix automata and bitsets. Buses
pending-prefix/reverse-suffix traversal, separate emission chains and set closures.
Complete canonical numeric macro-edge ledgers agree, preserving parallel
word/rule IDs. Their internal automata and BFS traces remain separate. A shared
third direct position/pending program checks the original word/rule equations
for the computed witness and complete negative reachability. That shared oracle,
JSON/gzip/hash/runtime/container/observer are not independent scholarly evidence.

All27originalpartials/exact absences, E901/E933nonpasses, raw sources/checksums,
separate witnesses, uncertainty, split/exposure logs, LFS and commit mapping are
preserved. No native role reassignment, feature/statistic or held-out evaluation.
All artifacts/TEMP local, no push/publication/contact/cloud/install/reset.
GoalACTIVE/about1%remaining with completion/checkpoint reserve. Structural fit
is not translation; no language, key, meaning or decipherment established.

## Verification and exact aggregate

257owned models,17434message-membership comparisons against exhaustive bounded derivations/direct DP/two NFAs,18frame refusals and14cap/time censors; complete source/checksum/certificate input fixtures and six reader caps; four fresh full outer flows, six reader faults, three disagreements, a complete-input censor, whole-ledger mutation/missing/logical-cap checks, runtime/report/terminal/binary-blob/bounded view controls. Shared direct DP and serialization disclosed.

Original final SHA256 588e9f07947feafe85bd5570c88ef4123652b067ac17cb291c56ab20db908c2a.

```json
{
  "input_frames": {
    "model": {
      "raw_bytes": 170926,
      "raw_SHA256": "19cd4f3dc7d405da03a0b050046be99fe4716a591361372c98cdeea8cd1a7b61",
      "decoded_bytes": 170926,
      "decoded_SHA256": "19cd4f3dc7d405da03a0b050046be99fe4716a591361372c98cdeea8cd1a7b61"
    },
    "reference": {
      "raw_bytes": 304,
      "raw_SHA256": "01eeee8055f9ee121c5db997184a7af6fa314b20baf4ff8cc374dea4ee8f6429",
      "decoded_bytes": 475,
      "decoded_SHA256": "fc08023da083fd61f4c93f32e4311eb96d7718713957eb8670a69f41995f045e"
    },
    "alternative": {
      "raw_bytes": 457,
      "raw_SHA256": "c7406c5a7cfab7dc68aed0c275dd32e5487ea6966231e35a4c6b8ab4bb7fbdc8",
      "decoded_bytes": 974,
      "decoded_SHA256": "b25f1d89f49d8a0e703eb26515bc2d30c49bcfa167c0a71589714d589718becb"
    }
  },
  "input_counts": {
    "words": 2257,
    "rules": 1468,
    "alphabet": 52,
    "keys": 2,
    "labels": 17,
    "original_ciphertext": 41
  },
  "macro_edges_by_key": [
    5664,
    3938
  ],
  "macro_edges": 9602,
  "pending_states": 48,
  "original_frozen_message_both_certificates_valid": true,
  "distinguishable": true,
  "witness": [
    9
  ],
  "shortest_witness_length": 1,
  "reference_accept": false,
  "alternative_accept": true,
  "complete_language_exhaustion": false,
  "direct_positive_and_negative_membership_certified": true,
  "ledger": {
    "status": "COMPLETE",
    "rows": 9602,
    "decoded_bytes": 886018,
    "decoded_SHA256": "1f255956cb8daa35ef5fff91bc7e52fd25e2ed698f7fd78afeb11e5acecf7e8c",
    "compressed_bytes": 66474,
    "compressed_SHA256": "5f3d5c108ce1bfbbeae919696cf3e6502ebc7f491677954e7a0a5692c67d219e"
  },
  "prediction_pass": true,
  "P1": "FROZEN_KEY_LANGUAGES_DISTINGUISHABLE",
  "no_native_input_or_new_key_or_independent_holdout_evidence": true
}
```
