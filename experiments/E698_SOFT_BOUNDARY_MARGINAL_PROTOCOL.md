_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E698 — Source-free exact unknown-space character-model qualification

Motivation: E693 hard dictionary coverage can fail; E695/E697 dictionary-free
continuous character priors have limited positive recovery and wrong-preference
witnesses. Qualify a separate soft boundary model, without modifying any frozen
prior/search or retrying their controls. No source training or actual decoding
in this qualification. No accuracy improvement predicted.

Given a fixed alpha1/10 order2 prior whose explicit character alphabet includes
ASCII SPACE, and a nonempty string of allowed non-space letters, admissible
renderings insert zero/one space at each of n−1 internal boundaries. No leading,
trailing or repeated spaces. Each of the2^(n−1) distinct rendered strings is
scored by the same normalized character model including BOS/BOS and EOS.
Output the exact SUM of these probabilities, not the maximum/path count alone.
This is a marginal likelihood of the unspaced string under a declared deletion
observation, not a calibrated truth/language probability. No dictionary required.

Also output exact maximum individual rendering probability, full count of tied
maximum renderings, and up to two lexicographically sorted cut-list witnesses
(include final letter indexn). Word cuts emit a SPACE only in the hidden rendered
model string; observed letters remain unchanged. No candidate word meanings.

Forward states are two-letter LM contexts; after each observed letter at most
two contexts survive (previous letter/current or SPACE/current). Branch to
emitcurrentletter, or SPACE then currentletter at internal positions; merge
probability mass and exact Viterbi tie counts separately. Sum/end-score all
final contexts. Reject empty input, spaces in observed input, unsupported letters,
invalid priors or missing SPACE. No normalization/transliteration/deletion.

Implement exact Fraction arithmetic and separate numerically stable log-sum
forward mass. The log version is approximate and never certifies close ranks.
No best rendering inferred from floating scores. Do not exponentiate long-text
mass into underflow. Qualify both against independent explicit gap-subset
enumeration and direct probability products; no producer DP/prior imports in
the exhaustive oracle. Agreement tolerance1e-10 for log mass, fixed prospectively.

unseen/space/empty rejection, mass versus max distinction, boundary-string
count, immutability, no gap beforefirst/afterlast, and no hard vocabulary.
1024 seed698 cases: alphabet2..4, observed lengths1..8, fixed random synthetic
training strings with known spaces. For every case enumerate every internal
gap subset; compare exact total/max/count/all witnesses and probability<=1.
Record all cases/renderings/scores. Add two uniform-count fixed stress cases:
length64 exact and4096log, compare independently to
p^(n+1)*(1+p)^(n−1), where p=1/V is uniform outcome probability.

Freeze code before running, independent saved-output audit, retain failures,
plain-language report/state/localcommit. No actual medical/native/protected
source text, key search, downloads, GPU, Azure, image, contact/publication/reset.
Future source use requires a separate prospective protocol and new controls.
STOP physicalDisk154/NTFS140. No novelty claim.
