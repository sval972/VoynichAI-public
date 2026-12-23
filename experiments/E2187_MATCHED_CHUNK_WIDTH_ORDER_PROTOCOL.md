# E2187. Spelling order with documented and width-matched artificial chunks

## Input and candidates

One exact strict derived E008 TRAIN pass for each independent
phase. Path `results/E008/v1/converted_loci.jsonl.gz`,
SHA256 `b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8`.
Keep full literal typed words, E2089 checked original group spans,
E1711 roles, literal page order, physical grouping and witnesses.
No raw, images, protected data, other sources, previous output
payload, uncertain spacing projection, or replacement reading.
[Prior checks](20261118_E2187_CANDIDATE_DECISION.md) and
[preselection before reuse](20261118_POST_E2186_PRESELECTED_TRAIN.md).

For each word keep E2111's first and last full documented chunks
covering at least two typed signs at each edge. Keep the observed
literal middle and the multiset of its documented chunk widths.
Enumerate distinct orders of those widths to partition that same
middle again. The actual width order is always the documented
anchor. Every other legal partition is determined by the length
sequence and actual fixed literal word. It may cut through a
documented group. For each partition enumerate every unique
permutation of its intact chunks and deduplicate by literal
typed spelling. Retain only candidates with the same fitting
stock membership as the actual word. Include the observed
spelling in every partition's support.

The primary paired comparison needs a mobile documented
support and at least one artificial partition with the same
number of distinct supported typed words that offers at least
one different spelling. Partition alternatives with identical
conditioned candidate sets are counted once, whether or not
their original segment boundaries differ. Equal weight goes to
each distinct matched alternative candidate set. No selection
depends on a fitted score. Fix no more than 24 width orders
including the actual order, at most 4,096 raw chunk permutations
for any partition, and at most 16,384 total raw permutations
per word before deduplication. A cap censors the entire word in
both arms. Lower width, insufficient pieces, same widths and
partitions with different legal roster sizes are logged.

## Forecast and decision

Hold original E2111 roles and strict physical four-fold fitting,
with the fifth assessed. Use its complete, pairwise shared
longer continuation and shared position factors. A short and a
long sign-choice history score every allowed complete word.
They always share the candidate set within a partition.
Score the actual word with both laws and compute long minus
short conditional bits. Compare the gain with the documented
cuts to the mean gain across distinct size-matched alternatives.
Primary effect is documented gain minus alternative mean on
unfamiliar words. A smaller documented gain suggests that the
designated cuts absorb more of the longer context effect than
the artificial cuts in these conditional comparisons.

Require 100 paired unfamiliar words in 15 physical groups and
absolute effect beyond .02 bits for point and all-deletion
guard, with a sign-consistent 2,000 fixed group-resample
interval. Full and familiar companions use (150,15) and
(75,12), respectively. All use the same cap and preserve
candidate-set equality exclusions. Require consistent primary
negative, positive or equivalent outcomes in both witnesses.
The matched sets supply shape, inventory and membership but
can contain different individual candidates. Scope is the
specific conditioning intervention, not a production model
or historical interpretation. Adaptive TRAIN and related
witnesses limit inference. Keep a descriptive fingerprint of
eligible words and alignment without changing the corpus.

Before actual use independently enumerate owned width
layouts, normalize both known and unfamiliar classes, check
surface collisions, duplicate alternative supports, frozen
class size, caps, and a planted direction with 2 versus 2
surfaces. Complete both invented phases at actual source
schema size and verify emitted group counts, inferences and
source custody. Run the 84 shared correctness checks.
Cap each local phase at 240 seconds, 768 MiB, 8 MiB decoded
output and 32 MiB total package with group checkpoints.
Preserve originals and retire untouched passes on failure.
