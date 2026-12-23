_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Independent descriptions for two numbered plate lists

21 December 2026 · Text-only supply check · Keep the key and descriptions away from future readers.

**Six distinct single-name plates have explicit grouped heads at the stem end and five have an explicit solitary contrast in a different author's flora.** These are candidates on paper. All eleven depictions, edges, occlusion states, rights for any specific digital image, and masking feasibility are unknown. No visual check or launch. No evidence for any manuscript identification.

## Sources and exclusions

The previous [Reed comparison](REED_PANEL_CUSTODY_20261221.md) had three positive plate units in the formal join and no certified isolation. No old grades, Gerard, Fuchs or held sources used. Here D is Dana with drawings credited to Marion Satterlee, T is Traill with plates credited to Agnes Fitz Gibbon, and the separate description is Miller and Whiting (M). These are different works with their own author credits. D uses Gray for description and M follows Gray's family order (D 254–258, M 141–143). The books do not establish independent botanical discovery or absence of copying.

Project Gutenberg catalogues below mark each book public domain in the US. Use limited to the local original plain texts, with any notices left intact. Acquisition on 21 December 2026 via [listed mirrors](https://www.gutenberg.org/MIRRORS.ALL) following [automated access rules](https://www.gutenberg.org/policy/robot_access.html). No direct automated ebook download from the main site. ibiblio returned 403, no further requests there. First mirror D lacked the expected number in the header and wasn't retained. UK mirror D checked by title. No images, mixed archives, scripts or third-party OCR corrections. The three byte streams are in literature/raw/Flora_20261221, named by ebook number with .txt. A truncated digest copied into the new checker first halted parsing. Restored all digits against the acquisition record and original bytes.

* D, [How to Know the Wild Flowers](https://www.gutenberg.org/ebooks/72056), 1893, digital release 6 November 2023, [text](https://www.mirrorservice.org/sites/ftp.ibiblio.org/pub/docs/books/gutenberg/7/2/0/5/72056/72056-0.txt), 439695 bytes, SHA-256 `3e61b0b0e78137fccac4e8d89bfc5d333d993509492844ad75d984e5bacb24c2`.
* T, [North American Wild Flowers](https://www.gutenberg.org/ebooks/56288), undated in retained title matter, digital release 2 January 2018, [text](https://mirrors.xmission.com/gutenberg/5/6/2/8/56288/56288-0.txt), 119437 bytes, SHA-256 `dd137e7dbc65041f3d8873bce68f8fe5fbf6c0bc014a56aad87b2568a4b9a36e`.
* M, [Wild Flowers of the North-Eastern States](https://www.gutenberg.org/ebooks/73825), 1895, digital release 13 June 2024, [text](https://mirrors.xmission.com/gutenberg/7/3/8/2/73825/73825-0.txt), 453618 bytes, SHA-256 `fb65958f7e90e7c4c8a7a54f0e90c192308ce6a20d64b24339eba4152885a550`.

## Reproduction and losses

Run `python -I -B -S tools/herb_plates.py`. [Code](../../tools/herb_plates.py) compares two ordered Roman lists (D 295–516, T 35–85) with every corresponding numbered caption. The key gives 1-based group start, caption and flora heading lines. Require full alphabetic binomial in list and flora heading, exact after case and whitespace normalization. No synonym, abbreviation completion or spelling repair. An initial in a D caption can corroborate a full name in that same numbered list. Each italic field in the T list names a subject except two marked vernacular/family aliases. T V gives two species on a single continued line, with a page number embedded. D includes a wrapped epithet and ditto marks. Count the latter as incomplete if the genus is missing. M gave 305 starred heading lines with an italic field, 299 exact two-word names, excluding five varietal forms and one hyphenated epithet. This formal check makes no claims about unparsed species.

|Record|Numbers|Name slots|Different full names|M links|Single consistent unadapted plates|With M link|Cluster|Solitary|
|---|---:|---:|---:|---:|---:|---:|---:|---:|
|D|104|110|109|82|89|67|6|4|
|T|10|31|31|21|1|1|0|1|

Last two columns use only single-name numbers with caption agreement and no listed adaptation. Six D numbers list two subjects and nine T numbers list multiple subjects. D XII and LXVI captions have common labels only. D XXXVIII and XLI differ from the list in the epithet. Set aside all seven numbered adaptations named in D 116–122. T IX alone is single. No repeat full keys within either list. Fifteen full names recur across books, leaving 125 distinct names and 90 distinct formal matches. Before plate exclusions these yield seven cluster, seven solitary, nine mixed, seven scope unclear and 60 insufficient. No inference by silence.

Applied the [existing criterion](../../experiments/PLANT_SWAP_PREPARATION.md) to M description prose before its illustration marker. Reviewed head, terminal, grouping, one, single and solitary cues in context. Human-readable decisions and source spans encoded for replay. A single bloom per stem can qualify even on a plant with other stems. A terminal grouping of many flowers alone does not qualify. In D LV the normally solitary head has documented bunched exceptions (M 4710–18), so mixed. D XXXVII at M 1380 has plural single flowers and plural stems, no explicit one-per-stem relation. A flower per leaf (6680) and one open at a time (9123 entry) also remain unclear. D LVI explicitly includes terminal **and** axillary groups, retained with that warning. An isolated pictured branch could differ from any general description.

|Text expectation|Single-species candidates by number, with M evidence lines|
|---|---|
|Grouped terminal heads|D XXXII Eupatorium perfoliatum 4740–42, LVI Inula helenium 5073–75, LVIII Bidens frondosa 5295–96, LX Tanacetum vulgare 4668–70, LXXVII Eupatorium purpureum 4800–04, LXXXVI Erigeron bellidifolius 4313–16|
|Explicit solitary|D XX Gaultheria procumbens 6550–51, XXXIV Parnassia caroliniana 3284–89, LXXIX Trillium erectum 9252–53, CIII Asarum canadense 8537–38, T IX Sarracenia purpurea 959–60|

