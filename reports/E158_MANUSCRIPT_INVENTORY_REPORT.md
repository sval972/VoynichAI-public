_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E158: More known-script data is available, but manuscript grouping matters

2026-10-02. [Protocol](../experiments/E158_manuscript_inventory_protocol_v1.md), [summary](../results/E158/v1/summary.json), all documentary groups, planning roster, verification.

## Documentary inventory

The retained catalogue has 202 rows and 94 exact nonempty (library, shelfmark) keys. All rows have documentary identity fields, while 82 dates are unspecified. There are 183 author-train and 19 author-test rows. Exact archive associations yield 132 unique XML/JPEG pairs; 70 catalogue rows have no retained JPEG member under the same basename. Original fields/byte spans are preserved without trimming or alias merging.

Sixteen exact groups contain both author roles, covering 56 catalogue rows. This does not establish an error in the authors' intended page-level evaluation or a claim about shared scribes. It shows that author train/test page labels alone cannot guarantee an unseen documentary manuscript. Entire mixed-role groups are excluded from our proposed new cohort. Different exact keys may still be aliases or related manuscripts; independent identity review remains needed.

After excluding those groups, unavailable pairs, unknown author roles and the two already exposed groups, 67 additional exact groups are structurally eligible. The registered requirement of at least four passes. Candidate selection uses metadata only and lexicographic identity/filename order; no new transcription, image score, plant name or model output guides the choice.

## Bounded planning roster

| Documentary identity | XML filename | Catalogue script | Catalogue date | Image bytes |
|---|---|---|---|---:|
| BnF / BnF héb. 1 | btv1b105467932.xml | Ashkenazi | 1286 | 3442007 |
| BnF / BnF héb. 102 | btv1b10539499b.xml | Ashkenazi | 1581 | 2249472 |
| BnF / BnF héb. 103 | btv1b10539500z.xml | Sephardi | unspecified | 1421242 |
| BnF / BnF héb. 104 | btv1b10539501d.xml | Ashkenazi | unspecified | 3072397 |

The four planned image members total 10,185,118 bytes and XML members 190,257 bytes. All four image-range recipes meet the existing bounded-member rules. No request is made. No future FIT/CAL/test role has yet been assigned, and the catalogue dates/styles are documentary fields rather than independently established historical dates or glyph policy.

The roster is only a concrete acquisition possibility. It is not a representative sample, validated source truth, completed corpus or publication/redistribution authorization. Source1/2 remain exposed pilot material. Native final26groups and external author-test text/pixels remain closed.

## Verification and strategy

Thirty fixtures check exact identity, duplicates, missing associations, cross-role exclusion, unknown roles, source exposure and deterministic roster selection. Independent CSV/raw-span parsing and binary central-directory reconstruction check all202rows, documentary groups, candidates and selected recipes. Prior hashes pass; source versions remain unchanged.


## Plain-language explanation

We looked at the catalogue and file list, without opening any new manuscript pictures or text. There is enough linked material to move beyond the single practice page.

We also found that some manuscripts have pages marked both training and test by the dataset authors. That is not automatically wrong, but it would not test our ability to read a completely unseen manuscript. We will keep whole documentary groups separate for that purpose.

Four concrete possible sources are listed above, but nothing has been downloaded or trained yet. Names and catalogue entries do not prove that different sources have different scribes or perfect labels. Next we will lock a broader data plan and keep its later evaluation sources unopened until the reader and test rules are fixed.
