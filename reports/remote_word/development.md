# E2413 | Development

[Rules](../../experiments/E2413_MODEL.md). All log scores are mean bits per eligible token within a sheet, then averaged over contributing sheets. Higher is better. Net compares added with disrupted. The range resamples sheets at fixed fits. Worst drops one evaluation sheet. Diagnostics on first appearances and the subset with no near antecedent use the same fits. Each case links to the per-sheet sums, every omission, component weights and support.

|Case|Positions|Sheets|Base|Added|Disrupted|Gain|Net|First|Non-near|Worst|Low|High|Pass|
|---|---|---|---|---|---|---|---|---|---|---|---|---|---|
|development-IT|17427|45|-11.4259986|-11.4206557|-11.4242923|0.0053429|0.0036366|0.0076393|0.0067606|0.0044895|0.0028620|0.0082393|False|
|development-ZL|6344|45|-11.4643747|-11.4542945|-11.4614286|0.0100802|0.0071341|0.0119061|0.0058859|0.0085655|0.0047719|0.0156192|True|

Fitting types sum across the five overlapping fits. References count distinct anchors once per event. Changed pool compares the normalized side weights, including changes with zero probability on a particular answer. The last column counts numerical differences in the exact and disrupted component log scores for the observed outcome, without applying any screen to that count.

|Case|Types|Movable|Changed|References|Known|Supported|Movable refs|Changed refs|Changed pool refs|Events with changed pool|Changed term|
|---|---|---|---|---|---|---|---|---|---|---|---|
|development-IT|21995|18753|15418|2085645|1562396|1562396|980043|736722|733800|17366|14481|
|development-ZL|11278|8829|6879|354075|253765|253765|140804|102022|101976|6248|4653|

## Overlapping summaries

First and seen partition the opportunities. Distant is a subset of first. Related is its complement over all events, including exact returns. Each subset uses equal weighting of the sheets represented in that subset. The pooled ratio weights positions equally instead.

|View|Population|Events|Sheets|Gain|Net|Pooled gain|
|---|---|---|---|---|---|---|
|development-IT|all|17427|45|0.0053429|0.0036366|0.0035557|
|development-IT|distant|4597|45|0.0067606|0.0034855|0.0073868|
|development-IT|first|10793|45|0.0076393|0.0050676|0.0067209|
|development-IT|related|12830|45|0.0037861|0.0036981|0.0021830|
|development-IT|seen|6634|45|-0.0017523|-0.0006855|-0.0015938|
|development-IT|train|11259|36|0.0032202|0.0012847|0.0037789|
|development-IT|validation|6168|23|0.0066430|0.0050939|0.0031482|
|development-ZL|all|6344|45|0.0100802|0.0071341|0.0046771|
|development-ZL|distant|2367|45|0.0058859|0.0048819|0.0079421|
|development-ZL|first|4534|45|0.0119061|0.0083021|0.0078881|
|development-ZL|related|3977|44|0.0133399|0.0079172|0.0027339|
|development-ZL|seen|1810|42|-0.0002517|0.0008733|-0.0033663|
|development-ZL|train|4133|35|0.0056691|0.0043150|0.0037888|
|development-ZL|validation|2211|23|0.0131797|0.0110227|0.0063376|

## Omission influence

Loss is the full mean minus the remaining mean after dropping this sheet without refitting.

|View|Sheet|Events|Sheet gain|Mean after omission|Loss|
|---|---|---|---|---|---|
|development-IT|q1-1|78|-0.0018132|0.0055055|-0.0001626|
|development-IT|q1-2|31|-0.0074336|0.0056332|-0.0002904|
|development-IT|q1-4|110|0.0091878|0.0052555|0.0000874|
|development-IT|q10-1|14|0.0052051|0.0053460|-0.0000031|
|development-IT|q13-1|563|-0.0009647|0.0054862|-0.0001434|
|development-IT|q13-2|708|0.0060496|0.0053268|0.0000161|
|development-IT|q13-3|523|-0.0017044|0.0055030|-0.0001602|
|development-IT|q13-4|476|0.0001619|0.0054606|-0.0001177|
|development-IT|q13-5|1305|0.0028291|0.0054000|-0.0000571|
|development-IT|q14-1|1038|0.0019684|0.0054196|-0.0000767|
|development-IT|q15-1|123|0.0102436|0.0052315|0.0001114|
|development-IT|q15-2|187|0.0157148|0.0051071|0.0002357|
|development-IT|q17-1|70|0.0406489|0.0045404|0.0008024|
|development-IT|q17-2|223|0.0021179|0.0054162|-0.0000733|
|development-IT|q19-1|346|0.0106704|0.0052218|0.0001211|
|development-IT|q19-2|197|0.0122355|0.0051862|0.0001567|
|development-IT|q2-1|82|0.0014710|0.0054309|-0.0000880|
|development-IT|q2-2|47|-0.0084594|0.0056565|-0.0003137|
|development-IT|q2-3|96|0.0142526|0.0051404|0.0002025|
|development-IT|q2-4|44|0.0002337|0.0054590|-0.0001161|
|development-IT|q20-1|1249|0.0053557|0.0053426|0.0000003|
|development-IT|q20-2|767|0.0035685|0.0053832|-0.0000403|
|development-IT|q20-3|1320|0.0050135|0.0053503|-0.0000075|
|development-IT|q20-4|1573|0.0007337|0.0054476|-0.0001048|
|development-IT|q20-5|1468|-0.0003593|0.0054725|-0.0001296|
|development-IT|q20-6|1934|0.0038341|0.0053771|-0.0000343|
|development-IT|q3-1|240|0.0036762|0.0053807|-0.0000379|
|development-IT|q3-2|129|0.0061466|0.0053246|0.0000183|
|development-IT|q3-3|137|0.0127442|0.0051746|0.0001682|
|development-IT|q3-4|217|-0.0011159|0.0054896|-0.0001468|
|development-IT|q4-1|72|0.0027185|0.0054025|-0.0000596|
|development-IT|q4-2|193|0.0092009|0.0052552|0.0000877|
|development-IT|q4-3|79|-0.0002468|0.0054699|-0.0001270|
|development-IT|q4-4|31|0.0011833|0.0054374|-0.0000945|
|development-IT|q5-2|157|0.0020025|0.0054188|-0.0000759|
|development-IT|q5-4|110|0.0030384|0.0053952|-0.0000524|
|development-IT|q6-2|62|-0.0069850|0.0056230|-0.0002802|
|development-IT|q6-3|203|0.0061294|0.0053250|0.0000179|
|development-IT|q6-4|179|0.0039129|0.0053754|-0.0000325|
|development-IT|q7-1|181|0.0052189|0.0053457|-0.0000028|
|development-IT|q7-3|59|0.0428900|0.0044895|0.0008533|
|development-IT|q7-4|105|0.0032903|0.0053895|-0.0000466|
|development-IT|q8-1|27|0.0043887|0.0053645|-0.0000217|
|development-IT|q8-2|615|0.0033128|0.0053890|-0.0000461|
|development-IT|q9-1|59|0.0081616|0.0052788|0.0000641|
|development-ZL|q1-1|33|0.0027617|0.0102465|-0.0001663|
|development-ZL|q1-2|15|0.0195116|0.0098658|0.0002144|
|development-ZL|q1-4|19|0.0484515|0.0092081|0.0008721|
|development-ZL|q10-1|6|0.0338210|0.0095406|0.0005396|
|development-ZL|q13-1|224|0.0021249|0.0102610|-0.0001808|
|development-ZL|q13-2|251|0.0019849|0.0102642|-0.0001840|
|development-ZL|q13-3|243|-0.0062022|0.0104502|-0.0003701|
|development-ZL|q13-4|179|0.0033871|0.0102323|-0.0001521|
|development-ZL|q13-5|529|0.0027544|0.0102467|-0.0001665|
|development-ZL|q14-1|360|-0.0020868|0.0103567|-0.0002765|
|development-ZL|q15-1|52|-0.0042767|0.0104065|-0.0003263|
|development-ZL|q15-2|78|0.0103379|0.0100743|0.0000059|
|development-ZL|q17-1|39|0.0207640|0.0098374|0.0002428|
|development-ZL|q17-2|111|0.0016069|0.0102728|-0.0001926|
|development-ZL|q19-1|116|0.0012970|0.0102798|-0.0001996|
|development-ZL|q19-2|40|0.0107921|0.0100640|0.0000162|
|development-ZL|q2-1|12|-0.0219473|0.0108081|-0.0007279|
|development-ZL|q2-2|31|-0.0171411|0.0106989|-0.0006187|
|development-ZL|q2-3|20|-0.0040085|0.0104004|-0.0003202|
|development-ZL|q2-4|8|0.0129202|0.0100156|0.0000645|
|development-ZL|q20-1|429|0.0060564|0.0101716|-0.0000914|
|development-ZL|q20-2|249|0.0073284|0.0101427|-0.0000625|
|development-ZL|q20-3|494|0.0024329|0.0102540|-0.0001738|
|development-ZL|q20-4|560|-0.0003316|0.0103168|-0.0002366|
|development-ZL|q20-5|548|0.0062769|0.0101666|-0.0000864|
|development-ZL|q20-6|752|0.0041363|0.0102153|-0.0001351|
|development-ZL|q3-1|139|0.0267248|0.0097019|0.0003783|
|development-ZL|q3-2|43|0.0015641|0.0102737|-0.0001935|
|development-ZL|q3-3|53|0.0077601|0.0101329|-0.0000527|
|development-ZL|q3-4|84|0.0095944|0.0100912|-0.0000110|
|development-ZL|q4-1|30|0.0313421|0.0095970|0.0004832|
|development-ZL|q4-2|40|0.0365420|0.0094788|0.0006014|
|development-ZL|q4-3|23|-0.0092255|0.0105190|-0.0004388|
|development-ZL|q4-4|24|0.0515913|0.0091368|0.0009434|
|development-ZL|q5-2|6|-0.0051776|0.0104270|-0.0003468|
|development-ZL|q5-4|53|0.0197963|0.0098594|0.0002208|
|development-ZL|q6-2|17|0.0302251|0.0096224|0.0004578|
|development-ZL|q6-3|48|0.0262362|0.0097130|0.0003672|
|development-ZL|q6-4|69|0.0090641|0.0101033|-0.0000231|
|development-ZL|q7-1|47|-0.0189959|0.0107410|-0.0006608|
|development-ZL|q7-3|21|-0.0060264|0.0104463|-0.0003661|
|development-ZL|q7-4|44|-0.0128301|0.0106009|-0.0005207|
|development-ZL|q8-1|8|0.0767253|0.0085655|0.0015147|
|development-ZL|q8-2|169|0.0151265|0.0099655|0.0001147|
|development-ZL|q9-1|28|0.0208199|0.0098361|0.0002441|

2 verified receipts. 39.9 summed case CPU seconds through aggregation, excluding the separate replay.
