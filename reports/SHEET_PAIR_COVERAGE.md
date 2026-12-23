_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Can a word-pair forecast be checked across physical sheets?


## What was available

Each row below counts ordinary P0/P1 records before selection, then support with at least one adjacent pair. Tokens include usable isolates. A pair is ordered and can overlap another. Recurrent counts distinct pairs seen at least twice in that row's population. Elsewhere counts events whose pair occurs on another sheet anywhere in that reading and rule. Fitted counts events whose pair occurs outside this fold, and new counts events whose second word is absent from all eligible tokens outside this fold. These last two describe opportunity before any tuning. TRAIN and VAL are retained as provenance, both available for exploration.

|Rule|View|Label|Ordinary|Groups|Sheets|Sides|Lines|Tokens|Pairs|Recurrent|Elsewhere|Fitted|New|
|---|---|---|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|---:|
|Strict|IT|TRAIN|1861|45|37|96|1575|14251|12676|791|2435|2102|2028|
|Strict|IT|VAL|1117|26|24|49|937|7763|6826|293|1128|967|1158|
|Strict|IT|Both|2978|71|46|145|2512|22014|19502|1300|3563|3069|3186|
|Strict|ZL|TRAIN|1862|43|36|87|679|5656|4977|243|651|524|1033|
|Strict|ZL|VAL|1117|26|24|47|414|3077|2663|68|269|223|599|
|Strict|ZL|Both|2979|69|45|134|1093|8733|7640|398|920|747|1632|
|Local|IT|TRAIN|1861|45|37|96|1600|14491|12876|805|2472|2133|2049|
|Local|IT|VAL|1117|26|24|49|944|7811|6862|295|1140|978|1163|
|Local|IT|Both|2978|71|46|145|2544|22302|19738|1320|3612|3111|3212|
|Local|ZL|TRAIN|1862|45|37|96|1566|12376|10062|604|1827|1569|1601|
|Local|ZL|VAL|1117|26|24|49|922|6566|5226|193|770|655|911|
|Local|ZL|Both|2979|71|46|145|2488|18942|15288|974|2597|2224|2512|

The full tables include fold and sheet-by-label counts. Strict distinct pair totals are 16,977 and 7,014, of which 1,173 and 349 occur on multiple sheets. Common positions require the same literal locus, line kind, segment count and eligible ordinal in both readings. Strict has 6,608 pairs (4,208 TRAIN, 2,400 VAL) on 954 lines and 45 sheets. Local has 10,872 (6,994 and 3,878) on 1,745 lines and 46 sheets. These are positional proxies. Different cuts can cancel in total, so even these positions lack verified physical alignment. The primary uses each reading separately.

## Where support changes

* Starting from 22,745 IT and 23,197 ZL adjacent segment positions including damaged material, strict removes 3,243 and 15,557 respectively. Valid ordinary lines need a regular locator, no links, truncation or drawing interruptions, no unrecognized annotation, at least three segments, plain lower-case basic readings and certain divisions. This reproduces the builder's 2,512 eligible IT lines. Six of its 1,099 eligible ZL lines fail the annotation check. Local keeps the same whole-line safety rules but drops damaged slots and both neighbors of a doubtful boundary. Only consecutive original ordinals can form pairs. It adds 236 and 7,648 positions. Ten and 530 isolated usable tokens respectively have no adjacent partner. Eligibility is retrospective and selects intact contexts. Neither estimate generalizes automatically to damaged rows.
* For reconciliation only, subtract the earlier exception f111r.14 (12 words each). [Cheshire](CHESHIRE_ASSESSABILITY_DECISION.md) then matches exactly at 2,511 lines and 22,002 tokens IT, 1,092 and 8,721 ZL, 704 identical complete lines and 5,380 tokens. That spelling test does not select this study.
* [Older scope](FIXED_SCOPE_PROVENANCE.md) used extra role, structure and boundary rules (2,025 and 921 after quality alone), then 173 and 49 survived the combined masks before further selection to 209 records. [Local interior support](LOCAL_PAIR_COUNT.md) counted possible interior edges under additional vetoes, including the conservative directional union. It had 101/45 strict TRAIN edges, 101/156 local and no VAL edges. Those exclusions and the interior restriction do not define the released task. No previous attempt or reserved historical answer was reopened.
* The roster fixes 169 sides on 48 reflected collation sheets, 23 TRAIN only, 10 VAL only and 15 mixed. Sort by label composition then SHA-256 of the sheet with fixed prefix, assign round-robin to five folds before reading words. All panels and faces stay together. Strict pair counts by fold are 4065/4200/3596/6218/1423 IT and 1419/1695/1315/2509/702 ZL. Use equal sheet weights. Adjacent events, sheets from a common hand, and two readings of the same object do not provide independent replications.

## Exposure and verification


Reproduce locally from the root under the same grant. The [driver](../tools/sheet_pair_coverage.py) checks existing output bytes on replay. [Independent structural check](../tools/audit_sheet_pair_coverage.py) reconstructs ordinals, losses, shared positions and folds from metadata without spellings.

    python -I -B tools/check_development_groups_20261220.py
    python -I -B -S tools/check_sheet_pair_input.py
    python -I -B -S tools/sheet_pair_coverage.py roster
    python -I -B -S tools/sheet_pair_coverage.py inventory
    python -I -B -S tools/audit_sheet_pair_coverage.py
