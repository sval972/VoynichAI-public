# What can a hidden coordinate alphabet exclude?

**Decision.** The exact solver distinguishes order on a generated panel. The independently delimited examples in the printed key supply no such discrimination under anonymous sign names. Every rearrangement of the two published versions of *and* can be explained by some fixed pair of alphabets. A longer example gives an order-based rejection even in its published order. Its literal transcription is unsuitable as an unqualified positive. No Voynich signs were scored. The missing control is a set of clean, independently bounded inscriptions in the same key using enough first-only and second-only signs to force conflicting assignments in reordered rivals.

## What the key says

The 1628 instructions are for Kew, State Papers 106, box 5. DECODE identifies record 415 and dates it to 1628. The available edition describes three manuscript pages; the catalogue counts two image pages and marks access as requiring authentication. I used the public edition, including the photograph of the table in Figure 12. E973–74 had previously stopped at source readiness. [Edition, printed pp. 437–438](https://uu.diva-portal.org/smash/get/diva2%3A1997149/FULLTEXT01.pdf#page=23) · [DECODE record](https://de-crypt.org/decrypt-web/RecordsView/415) · [Prior decision](E974_KEY_INSTRUCTIONS_READINESS_REPORT.md)

The writer picks a cell carrying the intended letter, emits its column from **OPTIMUS**, then its row from **DOMINUS**. I treat the displayed V and the example's U as the same symbol. Five signs (O, M, I, U, S) can serve in either position. P and T are column-only; D and N are row-only. Repeated cells give alternative spellings. At each latent word end the writer may add one of A, B, C, E, F, G, H, S. The shared S therefore has three possible roles. Word divisions may be hidden, ordinary matter may appear in clear, and a separate numeral nomenclature is available for names. Failure to spell an entire inscription using coordinates would count one exception to the restricted full-content claim.

| Plain letter | Readable cells in the photographed table |
|---|---|
| a | OD, II, SS |
| n | UO, PU |
| d | ID, SI |

The first printed *and* is OD UO ID. The second prints **il** PU SI; the preceding prose explicitly gives I above and I opposite, and the cell gives **II** PU SI. The literal and the table-based reading are kept separately. The longer printed caption starts *Sime* while its superscript letters begin *time*. Its carrier, in printed order with line wrapping and editorial separators removed, is preserved in the control record. The reading includes an apparent digit sequence `10a` and additional characters that the coordinate or listed-null rules do not license under the supplied key. Its origin as a particular nomenclature code is unverified. A recoverable interior unit is OS UU MN ON MM IN followed by the optional null S, which decodes to *trieth*. The printed example supplies the boundaries used for this reading. The code also repeats the entire intended *time trieth at things* phrase using specified table cells. This latter reconstruction has no independent control status. Examples, exact transcribed carrier and explicit mixed-channel trial

## Ordered and count-only checks

Each opaque sign receives one global class for the entire panel. The budgets are two first-only, two second-only, four shared, one shared-and-null and seven null-only. Unused slots may have unobserved signs. A successful complete string has at least one pair; any pair can end a hidden word and take one null. The generous sensitivity lets the starting role reverse for each inscription, but still requires complete pairs. The count-only comparator uses identical budgets and can rearrange each inscription arbitrarily. The solver minimizes the number of entire inscriptions that must be excused. It saves a key and checks the achieved count by a separate parser. An exhaustive small-key comparison and full enumeration of small words check both optimization and parsing. A second SAT engine reproduced all 211 reported control minima, including the competing orders. [Frozen comparison](../experiments/KEW415_ROLE_ORDER_FEASIBILITY.md) · [Solver](../tools/kew415_role_solver.py) · [Tests](../tests/test_kew415_roles.py)

| Panel | Original ordered minimum | Count-only minimum | Result for the reordered panel |
|---|---:|---:|---|
| Both printed *and* examples | 0 | 0 | All 64,800 possible paired orders fit |
| Second *and* read from table | 0 | 0 | All 21,600 possible paired orders fit |
| Table-based pair plus the exposed interior *trieth* | 0 | 0 | 30/32 seeded reorders still fit; 2 require one exception |
| Two literal *and* examples plus the long literal carrier | 1 | 0 | 1 in the seeded reordered panel too |
| 18 generated full-content inscriptions | 0 | 0 | 5 with free starting role; 8 with prescribed direction |

For the exhaustive two-example bound, fix even and odd positions and allocate their shared signs first. At most two signs exclusive to either parity need no shared slot. The remaining requirements fit in all five shared slots or fewer for every enumerated ordering, even with the prescribed direction and no nulls. Each ordering is allowed a fresh hypothetical key, just as in the proposed native inference; the key within each panel is fixed. The supplied historical key itself rejects the printed `il` reading. The mixed dispatch (one genuine coordinate word, one clear word and one illustrative numeral group) has two non-coordinate strings under the known key and zero necessary exceptions after anonymization. Compatibility alone cannot recover which channels a writer used. The interior-word sensitivity is a third constructed offer from the same source and gives little protection from reordered rivals.

## Native opportunity, counted without scoring

E2315's released 99 agreed complete captions are on f71 and f72. Those are **two folio groups on one conjugate parchment sheet** in the physical roster. They account for 194 structural label locators. The additional 60 f73 locators give the zodiac atlas a second sheet. In the filtered pharmaceutical atlas, 119 label locators occur on three sheets (28, 48, 43); both witnesses are present at 116 (28, 48, 40). These are indexed opportunities, before checking clarity or delimitation. They cannot supply the historical calibration that failed. A new registration or a transfer to pharmaceutical writing is unwarranted. Structural inventory · [Original census test](E2315_CALENDAR_CAPTION_INVENTORY_REPORT.md)
