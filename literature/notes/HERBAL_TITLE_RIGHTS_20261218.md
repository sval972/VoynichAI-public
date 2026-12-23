# Which reproductions are documented?

18 December 2026, Chicago. Historical catalogue documentation only. [Original Mandragore attribution, inventory, versions and pins](HERBAL_SUCCESSION_SOURCES_20261218.md) · [list provenance and exposure](../../experiments/HERBAL_INSCRIPTION_CENSUS.md) · [independent checks](../../tools/check_herbal_inscriptions.py). No plate retrieval, thumbnail, viewing application, image model or OCR. No other manuscript exposure. The historical title links and all derivatives are exposed planning material.

## Item-level evidence

The BnF finding aids name the BnF manuscript department as repository. The whole-volume digitizations below are the top-level EAD pointers. The [BnF Europeana ARMA table](https://api.bnf.fr/index.php/fr/Europeana-ARMA) relates each to its exact shelfmark and Europeana record. It supplies identifiers without a rights column. The [Europeana catalogue service](https://europeana.atlassian.net/wiki/spaces/EF/pages/2324463617) returned these three XML records. Each names the same BnF holding, calls the work public domain and carries [No Copyright – Other Known Legal Restrictions](https://rightsstatements.org/page/NoC-OKLR/1.0/?language=en) with a link to Gallica conditions. The metadata licences do not themselves authorize image use.

| Shelfmark | Document identifier and metadata record | EAD indication | OAI datestamp UTC |
|---|---|---|---|
| Latin 17844 | [btv1b10032359h](https://api.europeana.eu/oai/record?verb=GetRecord&identifier=http://data.europeana.eu/item/9200519/ark__12148_btv1b10032359h&metadataPrefix=edm) | substitute | 2018-03-28 11:04:55 |
| Latin 17848 | [btv1b104651858](https://api.europeana.eu/oai/record?verb=GetRecord&identifier=http://data.europeana.eu/item/9200519/ark__12148_btv1b104651858&metadataPrefix=edm) | original | 2022-06-01 06:45:14 |
| Latin 17848 | [btv1b10036013d](https://api.europeana.eu/oai/record?verb=GetRecord&identifier=http://data.europeana.eu/item/9200519/ark__12148_btv1b10036013d&metadataPrefix=edm) | substitute | 2018-03-28 11:05:56 |

There is a consequential distinction at decoration level. All 198 Latin 17848 records reference the **original** identifier above. All 292 Latin 17844 records reference **btv1b8101768n**, absent from this ARMA table and these three notices. The [Gallica OAIRecord service](https://api.bnf.fr/fr/api-document-de-gallica) returned HTTP 403 for both detail identifiers, without retained payloads. The shorter BnF ARMA page timed out and the indexed release page succeeded. No barrier bypass. The three Europeana records document the book scans only. Do not silently substitute either another scan or a scan frame number for a catalogued side. For 17844 a later custodian needs a folio-to-frame check on the documented whole-volume reproduction or separate rights verification for the detail source.

[Gallica terms](https://gallica.bnf.fr/accueil/fr/html/conditions-dutilisation-de-gallica) and [BnF reproduction policy](https://www.bnf.fr/fr/faire-une-utilisation-commerciale-dune-reproduction) provide a documented route for credited, noncommercial use of these BnF public-domain book reproductions subject to the applicable conditions. Preserve “Source gallica.bnf.fr / Bibliothèque nationale de France” uniformly, with individual attribution and crop/mask provenance in the custodian record. Recheck conditions on any later authorized delivery, including access mode, third-party exceptions and whether attribution can be separated from revealing shelfmarks. No clearance here for automatic collection, public distribution, commercial use or unverified detail reproductions.

## Local metadata custody

Only these four new official metadata files retained in ignored `literature/papers/`. Source BnF/Gallica, [Licence ouverte de l’État](https://www.bnf.fr/fr/conditions-de-reutilisations-des-donnees-de-la-bnf), ARMA 2022 updated 2023, and Europeana CC0 metadata via the three XML links above. Retrieved 18 December 2026. Other policy and catalogue webpages consulted on that date as descriptions only, rights retained by their publishers.

| Local original | Bytes | SHA-256 |
|---|---:|---|
| [BnFARMA_Manuscripts.csv](https://transfert.bnf.fr/link/04a11228-2b4a-463e-bf55-15db5a3d1c27) |9068422|6312010e42805554a92109f3e2d140e7a4e4fb2a661c4ac3425ea101490553ce|
| Europeana_EDM_btv1b10032359h_20261218.xml |46015|6cdc90513f6ae0c2a7a658668655e2c1b77fa526746303640be5af8be0edf87d|
| Europeana_EDM_btv1b104651858_20261218.xml |46314|628fbbf1b596d54c2d6d653a0547755bab20e0962113d64bdd7646b6ee31f922|
| Europeana_EDM_btv1b10036013d_20261218.xml |46303|94ca1182f090d990813c8410cee6859c81f5b248ea503949f0e580aa1a30c53c|
