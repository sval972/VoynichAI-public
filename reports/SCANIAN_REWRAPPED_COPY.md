# Can a reader find a copy after its line breaks change?

On one independently documented duplicated chapter of the Scanian Law, seven-word windows located the corresponding place and recovered the exact hidden word at 13 of 45 eligible centers. At two more they located the right place but supplied the wrong spelling. A complete physical-line matcher made zero calls. No tested span met the chapter-wide reliability rule.

Danielsen identifies the duplicate around folios 19–20. Paola Peratello's Menota diplomatic edition of AM 28 8vo, version 1.0 dated 5 February 2023, labels the two consecutive copies chapters 66 and 67. Their word runs are 19r line 13 to 19v line 9, then 19v line 9 to 20r line 5, 62 tokens each. The editor accepts CC BY-SA 4.0. The published comparison already quotes the first copy. This is a discovery control on one copying event. We excluded the physical lines of Danielsen's worked variant from choosing internal target words. [Danielsen](https://tidsskrift.dk/danskestudier/article/view/146933) · [Menota edition](https://clarino.uib.no/korpuskel-api/rest?command=download-document&session-id=null&no-login=true&corpus=menota&document-id=AM-28-8vo)

The frozen matcher used only anonymous diplomatic words with a concealed central token. Chapter names, locations, modern readings and the concealed spelling contributed nothing to its ranking. It required a unique highest score and agreement at at least 80% of the visible positions. Search included other same-law windows, preserving repeated formulae. The absent comparison removed every window touching the earlier copy. Word-spanning physical breaks were joined for word windows and retained as fragments for whole-line comparison. The address grade required the same correspondence under every minimum word-edit alignment with the query word concealed. E2294 screened whole lines and E2302 tested fixed relative positions. [Rules and dated-order addenda](WHEEL_PAGE_AND_RUNICUS_FREEZE.md) · [Edition adapter](../tools/scanian_copy_control.py)

The original median eligible word had an uncertain neighbor. All ten planned spans and the physical-line baseline there were unusable. The secondary centrally chosen address in the longest certain run gave no release either. The entire-chapter sensitivity below followed these two outcomes. It includes all 45 eligible internal addresses and gives no independent held credit to a favorable example.

| Span | Right place and word | Right place, wrong word | Wrong place | Tie or below threshold | Unavailable | False release with copy absent |
|---|---:|---:|---:|---:|---:|---:|
| 3 words | 8 | 1 | 3 | 28 | 5 | 9/40 |
| 5 words | 9 | 2 | 0 | 23 | 11 | 0/34 |
| 7 words | 13 | 2 | 0 | 16 | 14 | 0/31 |
| Whole physical line | 0 | 0 | 0 | 30 | 15 | 0/30 |

At seven words there were 48 assessable first-copy windows and 12,072 wrong windows. Seven of the 16 present-arm refusals were ties. The shortest successful individual example was three words around *þa* on 19v line 10, matched on 19r line 14, with refusal when that copy was removed. At 20r line 1, the corresponding *hald* on 19v line 5 would incorrectly supply *hald* for the later *halda*. Finding the physical donor cannot reconstruct a change the later scribe made. The shortest tested length with neither a wrong address nor an absent release over the cohort was five. None from 3 to 21 recovered half the eligible words without a wrong release. Full counts including longer windows · [All-center matcher and baseline](../tools/scanian_chapter_sensitivity.py)

The existing protected development geometry has 1,000/814 clear three-word, 448/304 five-word and 216/135 seven-word windows in IT/ZL. Both line edges are protected. **Zero** eligible windows cross a physical line break in either witness. These are opportunity ceilings from widths only. Close the transfer at that limit. Geometry
