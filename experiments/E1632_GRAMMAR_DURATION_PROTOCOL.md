_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1632 — Exact fixed-grammar run moments at matched alphabet and length

## Inputs and shared law

Use the pinned E008 strict derived TRAIN conversion and exact E1495
compiled DFA once each per phase. The checksum histories are bounded
UNKNOWN, reconciled through E008, E1494–96 and E1592. The rendered
source, raw Stolfi rules and all original reading scopes stay closed.
No external, raw transcription, protected, image, prior result

Keep both strict recordings separate and omit actual manuscript
word one. Use the DFA's fixed 19-symbol alphabet and length range
of 1 through 48 for both models. Preserve excluded-word counts,
all original line identities and the grammar acceptance disposition
of every admitted word. Do not drop observed grammar-rejected words
from the native comparison. Fit one positive first-order Markov
letter law per view and physical fold, with a start state and a
half count per symbol. Use all admitted other-fold words with
no grammar-acceptance filter. Word lengths are given to both laws.

ALPHABET emits according to the fitted first-order law at the given
length. GRAMMAR uses the identical law conditioned on acceptance
by the unchanged finite grammar at that length. There is no
escape distribution, extra fitting or use of published weights.
The hard constraint is an intentional mechanism test, with its
actual coverage recorded separately.

## Exact expectation and decision

For each literal sign i and e, count maximal runs reaching one,
two and three signs. At fixed length, compute exact expected
counts under each law over all possible accepted words. Add one
reward when a run first reaches a threshold. Use common-denominator
integer Markov weights so path masses and rewards remain exact.
The reference auditor sums suffix acceptance masses at the
individual threshold events. Retain exact length normalizers
and expected counts. A required length with zero grammar mass
is a length-support failure. No dropping it after access.

Require at least 200 observed runs in 20 physical groups for i
in each view. Report e separately on the same support rule.
For each observed sign group sum expected counts across its
original literal length layout. Form survival ratios from these
expected counts, then average across the same physical groups
used for the original sign. These are ratios of expectations,
not means of simulated group ratios. Original moments come
from exact observed counts. Compute D=S2²−S3. Keep all group
rates and the 90% minimum equal-group grammar coverage check.

FIXED_GRAMMAR_ACCOUNTS_FOR_LITERAL_I_MOMENTS requires grammar
coverage at least 90%, GRAMMAR within .05 of the observed i S2,
S3 and D, and ALPHABET D more than .05 from observed in both
readings. Otherwise record the complete differences and
whether any criterion fails. This isolates the effect of the
declared grammar support on a matched base law. It does not
establish a full text generator or a physical writing system.

Verify both exact recurrences against exhaustive weighted
invented words, alphabet-only total mass, DFA length support,
actual gzip JSON Lines and single-document DFA intake, support
refusal and complete saved auditor output. Expected under a
minute per phase. Hard caps 180 s, 512 MiB, 16 MiB final and
4 MiB progress. Journal both reads. Preserve first failures
and retire unused passes. No retry, grammar or source expansion.
