# What a known plaintext calibration forces on an Alberti disk

After fitting the independently given plaintext–ciphertext pairs of one Genesis passage, the disk constraint forced the correct output for all 778 new indicator–letter pairs in Exodus and all 852 in Leviticus, counted once per pair per passage. Independent substitution alphabets left every new pair undetermined. An alternative encoder with the same calibration changed 35 of those Exodus answers and 39 in Leviticus. The difference makes a held prediction available when the generating rule and known plaintext can themselves be tested.

## What was held

We reproduced all 96 original planted passes from the November 27 generator and the pinned historical Latin. For each of the 32 original seeds, Genesis supplied one entire calibration passage. Exodus and Leviticus supplied two separate held passages with the same key. Only tagged rows in the fixed, 21-row schedule enter. All characters in the three marked words on each such row are retained. Seen pairs are a separate sanity check. The source alphabet fixes the order of 20 ordinary plaintext letters and four digits. The reader lacked the eight relative state positions and the identities and ordering of the movable ring. Unlabelled cipher symbols can be renamed consistently without changing the set of completions. [Frozen rules](ALBERTI_HELD_PAIR_RULES.md) · Original generator and normalizations

## Held forecasts

Counts below are correct / wrong / undetermined for indicator and ordinary-letter combinations absent from that seed's calibration. Each altered encoder swaps two ordinary letters in one state's substitution while preserving every observed Genesis correspondence. At least one swapped letter occurs in the held passage in every case. Relative permutations fail to commute, which certifies that these keys cannot be obtained by rotating one shared ring.

| Held book and counting unit | Genuine disk, disk reader | Altered encoder, disk reader | Independent-alphabet reader, either encoder |
|---|---:|---:|---:|
| Exodus, distinct pairs per passage | 778 / 0 / 0 | 743 / 35 / 0 | 0 / 0 / 778 |
| Exodus, letter occurrences | 1,280 / 0 / 0 | 1,233 / 47 / 0 | 0 / 0 / 1,280 |
| Leviticus, distinct pairs per passage | 852 / 0 / 0 | 813 / 39 / 0 | 0 / 0 / 852 |
| Leviticus, letter occurrences | 1,396 / 0 / 0 | 1,346 / 50 / 0 | 0 / 0 / 1,396 |

Both readers recovered every seen pair with either encoder. Exodus had 2,300 such pairs and 6,273 occurrences, Leviticus 2,369 and 6,783. The same 32 calibrations serve both books. Each result is conditional on the known ordinary outer order, the supplied state labels and the true calibration. It does not supply these inputs for Voynich.

## Why the forecasts are forced

Assign zero shift to the first state to remove the arbitrary common rotation. Enumerate every distinct state offset satisfying the known pairs and a one-to-one labelling of the ring. At a held position use all possible completions of each partially labelled ring. For independent substitutions the possible outputs are exactly the unused labels in the corresponding state. Small three- and four-position wheels were compared with exhaustive permutation search. For actual seeds there was one relative alignment each. A separate replay propagated offset equations from repeated ciphertext labels in Genesis, filled a sole remaining ring slot by bijection where necessary, and reproduced the full count tables for all 64 held passages. It used no held letters to choose an alignment. Exact enumeration and two full rival keys · [Independent equation replay](../tools/alberti_held_pair_replay.py)

For example, two independent-alphabet keys fit all the Genesis calibration in seed zero but return opaque labels 0 and 1 respectively on the held Exodus query with state 0 and ordinary letter at zero-based index 5. Both complete sets of eight permutations are archived. In this experiment repeated outputs across states and independently identified plaintext letters fix relative offsets; a well-located, previously unseen state–letter pair supplies the prospective check. Unknown plaintext and recurring in-text signs alone supply neither that calibration nor its test answer. No native decoding is proposed.
