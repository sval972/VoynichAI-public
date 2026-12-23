# E666: knowing where dictionary coverage applies is more useful than a count

## Plain-language explanation

**Question.** Can the correct map be extended through an incomplete dictionary
if we know only how many words it misses, or do we need more local information?

**Approach.** Reuse the six correct artificial-control seeds and the smaller
dictionary. One arm receives only the exact missing-type count. Another receives
an ORACLEmask telling which written word types are safe dictionary constraints.
All other word records remain, with their lexical membership unconstrained.
Both arms still lack paired adaptation-word meanings and teacher sign values.

**Findings.** In five jointly uncapped pairs, the mask gives more mapped signs
and more later readings in four, and ties in one. The sixth count-only case
hits its fixed check cap, so no information-comparison win is claimed there.
The simple C1system with16clues recovers all36signs even from count-only
information; four other count-only runs stall without new assignments.
All mask arms extend their seeds and make exact later readings with abstention.

**Significance.** An incomplete vocabulary need not prevent recovery if useful
coverage information is supplied. But the exact amount and location of that
information matter. A missing-word allowance alone is usually much weaker here
than knowing which individual words are covered. This helps identify what
evidence the research method needs, rather than mistaking dictionary failure
for evidence against a language.

**Limitations.** The count ANDmask are computed from known source answers.
They are oracle interventions, not available Voynich clues or recovered
meanings. Existing known alphabet, correct word-derived seed values and exact
artificial sign boundaries remain supplied. All source data is one exposed
DEVELOPMENTwork, not an independent hidden test. One capped case is unresolved,
not evidence that the mask is better. No manuscript word has been deciphered.

**Next step.** Check how the count-only success depends on an exact budget,
without increasing the unresolved case's cap. Then leave this oracle benchmark
cycle and return to independently supported source/word-boundary evidence.
A transcription confidence mask must not be confused with the lexical-membership
oracle used here; they concern different uncertainties.

## Coverage and complete case ledger

The adaptation input has3886distinct written word types/10000occurrences.
The design resource covers1865types;2021types(about52.0%)are absent, totaling
2330occurrences(23.3%). Common words can cover many occurrences while rare
forms create many missing TYPES. The budget counts distinct native-word types,
not source occurrences or distinct decoded plaintext types under arbitrary maps.

|Seed/control|Count-only final signs|Mask final signs|Count-only future exact/10000|Mask future exact/10000|Count-only status|
|---|---:|---:|---:|---:|---|
|C1_K04_DESIGN_ONLY|12|36|1430|10000|PROPAGATION_STALLED|
|C1_K16_DESIGN_ONLY|36|36|10000|10000|COMPLETE_WITNESS|
|C2_K04_DESIGN_ONLY|10|44|313|10000|PROPAGATION_STALLED|
|C2_K16_DESIGN_ONLY|27|44|4018|10000|PROPAGATION_STALLED|
|C4_K04_DESIGN_ONLY|4|53|5|9663|PROPAGATION_STALLED|
|C4_K16_DESIGN_ONLY|29|54|UNFINISHED|9731|CENSORED|

All determinate learned/seed readings are exact in these known positive
controls; unassigned signs produce abstention. C4mask K4/K16reads9663/9731
canonical future occurrences exactly and abstains337/269. Identical final
sign COUNTSdo not imply identical bound inventories or reading coverage.
Canonical/all-single alias and original/new-source type-role scores are retained.

For C4K16count-only,5000000checks are exhausted in its first round. The29
original seed values remain, no new binding is committed. Predictions record
MAP_UNAVAILABLEfor the unfinished learned map; the separate seed baseline reads
3300/10000exactly. We do not use this as a zero-accuracy result, information
loss proof or reason to silently raise the cap.

## Information and model distinctions

COUNT_ONLYuses unchangedE665bounded omissions on ALLoriginal word types with
B2021. Explicit OTHERcodevalues remain; no dictionary-supported singleton is
forced while unrepresented values can meet the budget.

MEMBERSHIP_ORACLEuses unchangedE664strict propagation on the1865affirmatively
covered native-word types. The2021other types and every source reference remain
in the case ledger as LEXICALLY_UNCONSTRAINED. They may read inside or outside
the resource; no negative-membership requirement or paired meaning is supplied.
This is a different stronger-information model, not deletion of awkward data.

The six old strictB0DESIGN_ONLYexclusions stay byte-identical linked references;
they are not rerun or revised. No same-algorithm runtime comparison is claimed.
The larger FULLresourceE664and this smaller mask-assisted model have different
constraints/information, so their raw coverage does not rank dictionary quality
or languages. No native spelling, source boundary or active dictionary is changed.

## Verification and scope

Eight adapter fixtures and independent input reconstruction verify type versus
token counts, consistent source meanings across references, aliases, mask
complement, all original memberships and absence of paired labels in fitting.
Oracle source answers are used only to prepare declared count/mask metadata;
actual teacher unit values first enter the post-freeze transfer audit.
Logical input separation is not double-blind research.

All12transfer traces independently replay: E665OTHER/support/budget certificates
for count-only, E664support/intersection certificates for the affirmative subset,
all unused inventory capacity and all original unconstrained word slots.
Every committed value(including checked capped prefixes)matches the known
teacher. No known positive model is excluded. Source-free qualifications remain
unchanged.311736future reading records and all denominators/censor scopes audit.

Six physical guards finish cleanly. Main transfer about22s, independent trace
audit about60s, future prediction/audit about9s each. No native/protected text/
image, new source download, GPU/Azure, publication/contact, reset, closed-gate
rescue, token/source repair or posthoc cap increase.

[Protocol](../experiments/E666_OMISSION_INFORMATION_TRANSFER_PROTOCOL.md),
transfer audit,
future scores.
