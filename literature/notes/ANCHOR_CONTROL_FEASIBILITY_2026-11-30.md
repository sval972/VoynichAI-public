_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Which historical controls have usable answers?


## Language-family refusal

Tamburini’s seven public files at revision `c2cb1626cab24fcff084c0caa73094bb2bb5a020` contain exactly two fields per data row. The header names the two languages. An underscore marks an unavailable partner and a vertical bar separates alternative forms. I inspected the loader as text and counted the downloaded records in memory. No external program was executed and no lexical entries were saved. Counts below treat a row with both fields present as one paired row. Distinct forms are counted within a language after separating alternatives. [Pinned public release](https://github.com/ftamburin/CSA_OptMatcher/tree/c2cb1626cab24fcff084c0caa73094bb2bb5a020) · [Upstream format](https://github.com/j-luo93/NeuroDecipher/blob/480bad2487820e3737fecfdd108214efa769e34b/data/README.md)

| File stem | Paired | Left only | Right only | Distinct left / right forms |
|---|---:|---:|---:|---:|
| uga-heb.no_speNoisy | 2,214 | 1,119 | 1,108 | 3,301 / 3,875 |
| uga-heb.no_speNL | 2,214 | 0 | 0 | 2,182 / 2,767 |
| StarlingDB_Ph-Ug | 105 | 30 | 28 | 134 / 143 |
| RWT2002_Luv-Hit | 59 | 38 | 38 | 107 / 109 |
| csyl-greek | 693 | 0 | 0 | 693 / 772 |
| linear_b-greek | 919 | 0 | 0 | 919 / 1,418 |
| linear_b-greek.names | 455 | 464 | 0 | 919 / 605 |

The noisy Ugaritic counts agree with the paper. The Luvian–Hittite file has 59 two-sided rows and 76 one-sided rows, where the article describes 60 and 75. The file defines the available cases. Randomly splitting rows can put the same written form on both sides. Grouping identical forms and all alternatives in their connected component could prevent that particular leak. It cannot tell whether two different inflections share an underlying root. The original authors say the morphological segmentation and affix markings were removed in the Ugaritic list. The upstream manifest contains no root crosswalk. Ringe and colleagues publish etymological judgments for Indo-European words, but no shared row-to-root key for these seven files. [Tamburini, §3.1](https://www.frontiersin.org/journals/artificial-intelligence/articles/10.3389/frai.2025.1581129/full) · [Luo’s upstream release](https://github.com/j-luo93/NeuroDecipher/tree/480bad2487820e3737fecfdd108214efa769e34b) · [Ringe and Taylor’s original judgments](https://tandy.cs.illinois.edu/cognations-2k-revised.pdf)

An absent-family panel can be constructed *nominally* by offering the Greek or Anatolian material to a Semitic query. It would also change the selection procedure, represented sounds and mixture of names and vocabulary. The Phoenician and Hebrew alternatives belong to the same family as Ugaritic. Equalizing list sizes is possible by subsampling, but the release contains no unrelated comparison vocabulary verified to match selection, transcription units and root coverage. The authors’ GPL-3.0 repository provides a citation request for code and data. I found no data-specific upstream permission for Snyder’s complete lexica in the upstream manifest and README. Its sole license file concerns an edit-distance dependency. I made no inference about third-party data rights from the article’s CC BY licence.

**Decision.** No truth-withheld baseline was run. A specific wrong-family rate on lists selected this differently would not answer the question posed. To change this decision, supply a reusable set of source-side root or independent semantic-group IDs plus comparable lexica constructed on a common sampling frame in related and unrelated languages. Check length and anonymous rank-frequency distributions before choosing any threshold. E049 concerned exact sorting, E692 documented false unique readings under a wrong dictionary and E2382 missed its held-name criterion. None supplies these missing controls.

## Baths: scene identity and facing poem


The historical writing supplies a key beyond the name in a modern catalogue. On printed p.55 of the 1566 *Synopsis*, chapter XXXVI, the prose explains that woodpigeons nest there. The first verse underneath says that the cave is pleasing to woodpigeons. Both are visible in the scan. Even if the heading and bath name are concealed, the remaining bird reference offers a motif to look for. The text transmits the same tradition as the pictures. Its value lies in identifying what can be keyed without consulting the placement of the Parma poem. [Printed p.55](https://archive.org/download/synopsiseorumqua00lomb/page/n58/mode/1up/scale/2/format/jpg)

In the authors’ printed table the consecutive openings from 1v/2r to 17v/18r have two named subjects on each opening. Eleven of seventeen have matching names. The six named mismatches start at ff.6v, 8v, 10v, 11v, 13v and 15v. This is an exposed within-book audit of the simple facing-page rule. It is neither seventeen independent books nor a test of an image matcher. The next opening includes an originally untitled item and is outside that count.

**Feasible next historical control.** Reserve other episodes and their images from a separate witness. Fondation Martin Bodmer, Cod. Bodmer 135 has full-page illustrations and a linked IIIF rights statement CC BY-NC 4.0. The catalogue records are public. No images from this witness were opened. An indexed listing incidentally exposed poem locations, so a different custodian must pick and key episodes without sending those locations, captions or the list to a reader. Withhold a whole witness from method setting. Require a choice among same-setting pictures or “none” and a separate, independently keyed choice of poem or “unassigned”. Include true and swapped or absent candidates. Count authentic historical mismatches separately from constructed negatives, and distinguish a single manuscript tradition from independent replication. Rights for each delivered photograph and the planned use still require verification. The Parma and Morgan examples above can explain the tasks but cannot earn blind credit. [Bodmer 135 manuscript and rights record](https://iiif.biblissima.fr/collections/manifest/2ae3060ee1144915afe3da9f70710a6a46f7bc8d)

