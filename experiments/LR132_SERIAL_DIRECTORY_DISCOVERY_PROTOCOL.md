_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# LR132 — Serial-directory and digitization-catalogue discovery

17 October2026, before new queries/implementation. LR131's three exact title/
year searches returned no results, not a library absence finding. E756's named
Mentz1912 critical source remains missing; LR115 cites a Dresden serial with
conflicting57/67 from dependent source/search records. This new scope asks for
the SERIAL DIRECTORY or a primary digitization record without requiring1912 in
the initial series result. This explicitly broadens discovery, not old gates.

## Fixed searches and selection

One managed call, exactly four queries in order, response_length long:
1. q='"Korrespondenzblatt" "Landesamts" "1912"', domains=['digital.slub-dresden.de'].
2. q='"Korrespondenzblatt" "Stenographischen" "Dresden"', domains=['zdb-katalog.de'].
3. q='"Korrespondenzblatt" "1912" "Dresden"', domains=['books.google.com'].
4. q='"Mentz" "Stenographiesysteme" "1912"', domains=['books.google.com'].

For each of these THREE primary platform domains open only the first eligible
returned record, in overall returned order, max3 record opens. Eligibility:
record TITLE explicitly contains Korrespondenzblatt and excerpt supplies Dresden
or stenographic institution; OR record TITLE contains Stenographiesysteme and
excerpt contains Mentz and1912. A different work merely citing the title is
ineligible. Primary record only, not search-result page/personal/commercial wiki.
Returned field truncation/missing required words means ineligible; preserve all
candidate decisions/source roles and first-eligible order. Year1912 is NOT
required for a serial SERIES lead, but no actual1912 volume is inferred.

Exact closed LR116/LR117 SLUB catalogue PDF URLs are excluded even if returned;
E754403 article/previous refused/challenged routes and CNT/Mentz1931/Johnen1917
substitutes excluded. No retry/TLS relaxation/challenge bypass/guessedURL orID.

## Bounded primary navigation

After an opened, admitted primary record, up to TWO navigation hops along its
FIRST eligible literal link in returned order, max6 follow-up opens total.
Eligible link must explicitly be the target work's digital viewer/manifest/PDF,
or a volume1912 record within the identified serial. A generic catalogue search,
unrelated year/article, physical holding/contact/login/terms/help page is not
eligible. Persist exact pointer and surrounding label BEFORE following it;
host must be institutional/repository/digitization provider explicitly linked
by preceding admitted record. A series record lacking a target delivery link
stops; no guessed volume or generated identifiers/paths. First failed step stops
that chain, no alternative link or return to a previous step. No finds/clicks/
extraqueries, ordinaryGET/download/images/screenshots/render/OCR/explicittext
extraction or rule argument evaluation. Only managed search/open metadata.
Incidental OCR/text is retained and exposed documentary DEVELOPMENT, not blind
confirmation; no additional rule page inspection. Delivery is a lead requiring
later frozen byte/container/source admission, not complete readable critical text.

## Gates and correctness

P0 exact calls/returns/candidate order/hashes/anchors/budgets/provenance.
P1 SERIES_METADATA_ONLY or EDITION_METADATA_ONLY where opened source explicitly
identifies it, otherwise NOT_READY; actual1912volume separate field UNKNOWN unless
explicit. P2 literal target delivery lead only or NOT_READY, never byte admission.
P3 retain57/67 source claims, no printed-digit resolution. No operational encoder.

Qualify source-free title-vs-citation/author/year/domain/lookalike/excludedURL/
first-eligible/no-fallback/hop-budget fixtures. Freeze producer and independently
implemented checker, commit BEFORE queries. Separate final implementation verifies
frozen sources/calls/time order/budgets, exact candidate title/excerpts and source
anchors, eligible first selection and navigation-label pointers, guards/exposure.
mechanical audit cannot certify source historical truth/completeness.

Expected managed calls minutes, localCPU record audit seconds/<2MiB artifacts.
Record/checkpoint each result/failure, unique local storage guards; stop/notify
Disk154/NTFS140. All artifacts/cache/TEMP inside project. Plain-language report,
source-role/exposure log, concise state at milestone and useful local commit.
Raw bytes/checksums/separate witnesses/uncertainty/frozen failures/split logs
preserved. No native/DCS/CATMuS/protectedbody/newnativeimage/globaldictionary,
language/sounds/key/meaning/translation/decipherment claim. No GPU/Azure/install/
reset/push/publication/contact. Latest66%remaining/34%used; continue toward20%
remaining, active scopes finished or safely checkpointed before stopping.
