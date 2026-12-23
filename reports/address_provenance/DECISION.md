_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Ten compatible identifiers, no verified physical alignment


## What can be checked

All ten references have a unique common **administrative** match across IT and ZL, on eight distinct physical sheets, if read as the printed numeric locus. The matched types in both are ordinary P0/P1. This convention is documented for the [publisher's explorer](https://simoneresearch.com/research/voynich/cite/) and consistent with the [lab's generated-text adapter](https://simoneresearch.com/research/voynich/lab/). The [18 December note](../../literature/notes/SCRIBAL_CHANGES_20261218.md) does not establish adoption of that convention by every reference in the separate proposal. No methods evidence inspected ties each proposed observation independently to those records. **Zero of ten references and zero of eight sheets have certified physical alignment here.** Retain them as unverified documentary references and end the check. No action on the underlying historical question.

|Interpretation|IT unique / ambiguous / unmatched / unavailable|ZL in same order|Both unique, same number and type|Distinct supporting sheets|
|---|---:|---:|---:|---:|
|Numeric identifier|10 / 0 / 0 / 0|10 / 0 / 0 / 0|10|8|
|Ordinal of all retained loci in numeric order|10 / 0 / 0 / 0|10 / 0 / 0 / 0|10|8|
|Ordinal of ordinary P0/P1 in numeric order|8 / 0 / 2 / 0|8 / 0 / 2 / 0|8|6|
|File order, paragraph or physical grouping, each|0 / 0 / 0 / 10|0 / 0 / 0 / 10|Unknown|Unknown|
|Unspecified multi-panel sequence or unknown convention|No verified mapping|No verified mapping|Unknown|Unknown|

Neither numeric-order illustration has unique support in only one edition. All recorded matches also agree on ordinary class. The matched totals are marginal counts under each convention. Equal totals do not imply that two rules nominate the same addresses. The receipt does not establish the number of addresses invariant across all three conventions. At most eight can be invariant and matched under all three. A reference might designate a numbered locus, prose ordinal or coupled fragment whose actual correspondence is unresolved. Counting compatible editorial records cannot enumerate all physical rows an author might have intended.

## How the information stayed separate

The positive-list check passed twice. Seven references retain TRAIN and three released VAL, on nine panels. Exact names from the scoped earlier table were checked against original group and sheet metadata, including named panels without merging them into a folio guess. No content was retrieved for any adjacent panel. The projector opened only the fixed immutable snapshot and required the original DDL and ordered index plan. SQLite authorization restricted column reads to source, page, group, split, locus identifier and locus type. Projection returned identifier and type only, with no quality decision. No body column, eligibility, record length, original position, linked study outcomes, third transcription, raw sources or image. Versions are conditional on the existing verified IT 2a/ZL 3b snapshot and build history. A per-row digest or physical linkage in the mixed record was deliberately unavailable. The first preflight caught a mistyped checksum in preparation, corrected against the original prior note before any database access.

[Invented ledgers](../../tools/address_rules.py) distinguish missing information from a known empty answer, tied candidates and unique or grouped records. Counts by lower/equal rank agreed with exhaustive order enumeration on 54,425 cases. Tests included inserted fragments, repeated typed labels, skips, header/terminal and object entries, continuation chunks, shared physical lines, paragraph resets, missing earlier panels, alien groups and content canaries. The fixture suite also proved denied access to mixed fields and blocked unrelated scopes in memory. The real inventory used [two rank algorithms](../../tools/address_envelope.py) within one read. Only aggregate counters survived. Checksums and prior pins are in lock.json.

## Shared numbering uncertainty

For each of the three available rules and each reference, assign one indicator for a unique IT answer, ZL answer, both unique, common number and type, and common ordinary number and type. For a global rule, minimize and maximize each total over the three columns. Per panel, sum extrema over whole panels. For separate references sum row extrema. For sheet coverage first take the union of successful references within each sheet. A panel cannot span sheets, so a sheet is unavoidable if at least one group on it must yield success, and attainable if some group can. Global choices couple sheets and were enumerated directly.

The exact **extrema are 8–10 references and 6–8 sheets** for each indicator and for all three coupling schemes. These are sensitivity limits for the stipulated rules, with no claim about which intermediate values are reachable. No documented panel-specific overrides found. Exhaustive checks evaluated 3 global, 19,683 panel and 59,049 individual assignments, plus 1,536 small artificial bound checks. Adding a convention with no specified address semantics removes the positive guarantee. The honest outer range then includes zero through ten potentially linked references and zero through eight sheets.

An [invented conflict](../../tools/address_redirects.py) shows why choosing separately can mislead. In one panel both editions list 1 label, 4 prose and 6 label. Reference 4 works only by identifier and reference 2 only by all-locus ordinal. In another panel a label numbered 2 versus 3 precedes common ordinary number 5. Reference 1 works jointly only by ordinary ordinal. The maximum common totals are 1 globally, 2 per panel and 3 separately. There is no single convention yielding all three.

## Version and physical ambiguities

* **Publication to edition.** A label before a paragraph shifts its prose ordinal by one. Skipping a number shifts later ordinals without changing the explicit identifiers. A statement binding the proposal's label format and edition to the citation convention, including labels, invalid entries and skips, or an authenticated contemporaneous reference table, would resolve that administrative question.
* **File, paragraph and panel.** Two wrapped chunks can be one locus. Two paragraphs can each have a second line. An earlier foldout panel may have contributed zero or many rows. A versioned structural order and continuation manifest, paragraph ID and boundary list, and the publication's precise panel sequence and reset rule are missing. No earlier panel was fetched to fill them in.
* **Physical line.** Two consecutive numbers can occupy one baseline in fragments or separate baselines under different link flags. Even matching link flags could be inherited. Only an independently constructed map of all portions, including skips, merges and abstentions, could resolve physical membership. It would still not verify a claimed intervention.

## External check on changing IDs

Searched public project and catalogue methods for stable line references, resegmentation, retained former identifiers, duplicate resolution, merges, splits and redirects. No raw catalogue or transcription data. No validation map meeting all conditions was verified.

* The [Homer Multitext navigational workflow](https://www.homermultitext.org/editors/docs/dse/indexingTextToSurface/) connects canonical line ranges and folio objects. An absent or duplicated line may leave a cited range unchanged with an editorial note. This requires textual correspondence, and the range alone cannot recover the old individual line membership.
* The [Princeton Geniza Project data dictionary](https://github.com/princetongenizalab/pgp-metadata) documents unique document IDs, associations between fragments and documents, and historical shelfmarks supporting older references. The catalogue granularity permits multiple documents per physical fragment. No row-level migration graph or evidence of independence from wording established by those fields.
* [IIIF Change Discovery 1.0](https://iiif.io/api/discovery/1.0/) describes streams of resource changes and availability. A removal and addition cannot establish which constituent lines descend from which. No inference from temporal proximity. Other search leads without verifiable, public methods or containing mixed records were set aside.
* [TEI P5 4.12.0 link](https://tei-c.org/release/doc/tei-p5-doc/en/html/ref-link.html), [licence](https://www.tei-c.org/guidelines/licensing-and-citation/). The [invented stand-off fragment](../../tools/address_redirects.py) uses directed old/new URI groups and local event labels. Explicit created/retired event references distinguish deletion from missing provenance. For a split a single relation records the original and both successors. Reverse lookup after a merge returns both predecessors. Page renaming, changed annotation IDs, split, merge, insertion and deletion round-tripped. Invalid target reuse, corrupt event type and fabricated redirects failed. These local constraints supplement TEI's generic association semantics. This is a software demonstration only, without full-schema or independent real-data validation.

## Verification and close

Run `python -I -B -S tools/address_rules.py`, `python -I -B -S tools/address_envelope.py`, `python -I -B -S tools/address_projection.py test`, `python -I -B -S tools/address_projection.py audit` and `python -I -B -S tools/address_redirects.py`. The metadata count is complete and spent. Receipt SHA-256 e861052a8bf4c684af2c47239b173957778d10647e9ae3f8df55e2d9180b1a92. No pending reviewer, new ID or approved extension.
