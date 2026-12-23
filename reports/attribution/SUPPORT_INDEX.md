_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# E2448 internal follow-up • disjoint support


## D. A worked catalog trace

The base data identify four volumes in two repositories. In V3 the indexed work M is a compilation. Part p31 maps to physical sheet s31 and contribution l31, whose topic X and copying role are attached to that contribution. Its local scribe 1 resolves through Aa → Ada → A. Local 1 on V4 resolves to B. The alias link to V1's writer is stipulated, never inferred from the shared numeral. V3's digest inherits the second catalog's attribution by an independent register. V4 cites that register directly. The shared root cannot be used as a second independent authority. In contrast V1 and V2 use the first root. The first allocation is l11,l12,l21,l22 and the second l31,l32,l41,l42, each in AX,AY,BX,BY order.

[Earlier documentation and rights](CATALOG.md) supply a schema crosswalk only.

|Invented requirement|DigiPal|Oxford TEI guidance|Biblissima|Still requires evidence|
|---|---|---|---|---|
|Stint and writer|Hand in Item Part, linked Scribe|handNote, locus or locusGrp and keyed person with scribe role|Participant role, identifier and optional certainty on scoped structures|Stable identity across volumes, distinct from name or local number, copying role and independent assignment basis|
|Work M and X or Y|Item content context|Intellectual items and hand ranges|Work, Text, HasPart|The actual writing contribution's subject and boundaries, rather than any topic in a volume|
|Physical and source independence|Part and date context|Unit and locus, bounded dates|Book, nested parts, repository and records|Sheet map, aliases, source genealogy, ambiguity coupling and verified repository history|

Cells in this table are possible representations documented in the earlier screen, not evidence that a catalog implements the full graph or lacks additional fields.

Offline checker accepts **only the built-in exercises** at the command line. It follows aliases and copied authorities to terminal roots, checks volume-local links, copying role, attribution basis and part nesting, then enumerates complete assignments. Repeated contributions and repeated sheets cannot supply distinct slots. The manual cases were fixed at f36272cab7. All 17 expectations matched. Eight malformed cases (cycles, dangling references, scope and field conflicts) were rejected before judgment. Of nine well-formed cases, ordinary and duplicated pass all assertions. A nested sheet collision, authorship alone, a compilation-level link or derivation from the compared cue leaves only one allocation. If the V3 source instead traces to first there are two disjoint physical allocations and separate repositories, but only two contributions outside first. Two source-separated allocations are impossible. For an ambiguous V3 person, only one allocation is guaranteed. For a missing source pointer with just two admissible independent roots, the root separation questions alone remain unresolved. The missing facts are the V3 identification and the true parent respectively. If the entire evidentiary basis is absent, those two roots cannot be assumed exhaustive.

## E. Adversarial completions

All seven predeclared cases passed without a repair. The assertions are one complete allocation, two physically disjoint, two also separated by repository, two also separated by root, and two also separated by both. D = feasible in every permitted history, U = unresolved, I = impossible in every history. The union allows links independently and can mix histories. Its D means possible under that relaxation only.

|Case|Exact|Union|Decisive link or obstruction|
|---|---|---|---|
|fork|DUUUU|DDDDD|V3 is A or B. If B, both southern volumes supply B. Resolve V3's identity.|
|lineage|DDDUU|DDDDD|V3 traces to first or second. Only second allows an entirely separate southern source. Verify the digest's parent.|
|collapse|DIIII|DDDDD|V3 and V4 are either both A or both B. The missing southern writer differs by world. No single world has both.|
|swap|DDDDD|DDDDD|Southern assignments can switch together. Both worlds work with different writer links. A common fixed mapping is not certified.|
|oneRoot|DDDII|DDDII|One copied source covers four southern contributions. All eight now share the first root.|
|oneRoom|DDIDI|DDIDI|One repository, two independent source roots.|
|uncertainFold|DUUUU|DDDDD|The last two southern parts use one sheet or two. Resolve that nesting.|

In collapse the relaxed upper bound counts two complete allocations, while the exact maximum is one in either interpretation. The union effectively assigns incompatible persons across linked volumes. Conversely a definite existence claim can survive a swap even if the actual mapping remains unknown. None of these logical tests authenticates an external record.

## Restart and verification

All A–E steps complete. Run locally from the project root, using only existing certificates or invented fixtures.

```
python -I -B -S tools/disjoint_profiles.py
python -I -B -S tools/check_disjoint_profiles.py
python -I -B -S tools/disjoint_catalog.py D
python -I -B -S tools/disjoint_catalog.py E
```

No save argument or remeasurement. A ledger verified from the published E2448 completion hash. D/E validator SHA-256 46ed93de67659e4a71254a3fca4889b331753e6309fdbec28aa61d962fab9a70. D allocation digest eaab7e31e4c50315148610ea52f7c12a5f0305903f287089ba8a64d83522cd4d, E eaaf698fe288fe86d6d51fb748a496d212a4e3c5825f1e67b317835db2306475. No new record intake, rating or ID.
