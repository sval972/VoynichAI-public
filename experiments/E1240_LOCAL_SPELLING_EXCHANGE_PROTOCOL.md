# E1240 — Compare whole-spelling attestation under exact local exchanges

Cycle 34 block 2. See
[the decision packet](20261104_CYCLE34_LOCAL_ORBIT_DECISION.md).
Freeze before using study inputs.

Use the same exact eligible derived TRAIN frames and E1182
exclusions. Keep grouped units, word breaks, word counts, source
identities, roles and physical folds. Use only noninitial words
with at least five units for pairing. Match within physical
group on word length, glyphs two and three, final glyph and
whether the word is line-terminal. In each bucket sort by
source index and then word position. Pair each unused earliest
occurrence with the earliest later unused occurrence on a
different line and with a different first glyph. Do not use
suffix spelling, vocabulary membership or outcomes in pairing.
Retain unmatched and inert cases.

Exchange everything after glyph three in each pair. The two
prefixes and their preceding contexts stay put. The two suffixes
start from the same context at the same age and keep the original
last glyph in each line. Verify the combined exact local event
multiset including context, age and stop. This preserves the
joint local score and line junctions for either placement under
the tested common law. It does not preserve whole-word identity.

Require at least 40 changed pairs across at least 10 physical
groups per witness before looking up attestation. Otherwise
UNASSESSABLE_EXCHANGE_SUPPORT and no scores. For each of the
two original and two exchanged spellings count exact occurrences
among noninitial words in the other four physical folds. Primary
is original minus exchanged fraction attested, averaging over
the two words per changed pair and then over contributing groups.
Use 2,000 paired draws, seeds 1240000 and 1240001. Both means
above .05 with positive lower limits give ORIGINAL_ATTESTATION_GAIN.
Both below −.05 with negative upper limits give EXCHANGED_ATTESTATION_GAIN.
Both ranges inside ±.03 give ATTESTATION_EQUIVALENT. Otherwise
UNRESOLVED. Log2 of one plus frequency is a secondary diagnostic.

A positive effect would establish greater reuse across training
groups at identical tested local factor products. It could reflect
longer orthographic constraints, a stock of forms or other mechanisms.
It cannot identify lexical meaning, physical units or historical
reading direction. Use one pass per witness and phase on exact
E1165 derived TRAIN frames only. Both history lookups missed the
bounded index. E1182, E1205 and E1238 establish the exact prior
TRAIN identity and adaptive exposure. No raw, image, protected,
external or reopened scope. Forecast under 45 seconds and 16 MiB
per phase, with caps of 300 seconds and 32 MiB. Preserve partials
and retire unused passes on failure without retry.
