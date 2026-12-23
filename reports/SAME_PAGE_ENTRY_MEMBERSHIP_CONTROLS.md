# Can three opening words recover the body of an entry on the same page?

**Close before manuscript scoring, 1 December 2026.** On 171 pages of the French craft manuscript the association model recovered the correct pairing 94 times, chose the wrong pairing 56 times and abstained 21 times. Its gain over the strongest simple comparator was **7.31 percentage points**. Ten points were required. At the size of the available Voynich comparison, recurring nonsense templates also passed once in five panels. The French result is evidence of some predictive association in this historical work, with insufficient discrimination for the proposed transfer.

## The observable

Two entries on one page each supply three opening words and three body words. Can the two openings be assigned to their respective bodies using *different* spellings? Montemurro and Zanette measured the distribution of words and relationships among sections. E1610 compared exact lexical overlap across adjacent lines, E2351 predicted locations of paragraph marks, and E2381 asked whether shared words recover groups of plant passages. This test withholds four token positions across the cut, learns relationships between different words elsewhere, and uses the other entry on the same page as the wrong answer. [Montemurro and Zanette](https://doi.org/10.1371/journal.pone.0066344) · [E1610](E1610_PARAGRAPH_OVERLAP_REPORT.md) · [E2351](E2351_HIDDEN_PARAGRAPH_MARKS_REPORT.md) · [E2381](E2381_REPEATED_PLANT_PANELS_DECISION.md)

The French source is the Making and Knowing Project's diplomatic *tc* XML for BnF fr. 640, version `34b3b138`. Headings, expansions, deletions, editorial comments and figures are suppressed. Marked illegibility or gaps retain an unreadable slot. Entries need a heading and an identifiable page and must have no continuation or part attribute. Marginal text blocks are excluded. The second source is the project's archived EEBO-TCP Gerard herbal. Chapter divisions identify entries. We used only text on the physical page where the chapter begins, dropping headings, figures, notes and running furniture. Editorial and OCR practices differ between works. [Columbia edition and reuse terms](https://edition640.makingandknowing.org/content/how-to-use) · Source files and checksums · [Gerard project source](../tools/gerard_paired_plate_intake.py)

Commit `78f29793be` fixed the roles, filters, model and decision before historical scoring. A hash assigns each distinct spelling exclusively to the opening or body vocabulary. Take three opening words from slots 1–8, withhold 9–12, and take three body words from slots 13–24. Screen **both** candidate bodies against **both** openings for identical forms, one-edit neighbors and forms sharing almost the entire shorter prefix. Select the first eligible pair per page in deterministic hash order. An unreadable or role-ineligible slot consumes its position. Entries without enough remaining words stay in the coverage counts. The native layout count precedes these spelling screens.

On distant historical page blocks, the model learns how often a given opening word co-occurs with a different body word. Frequent words are discounted and rare associations are shrunk toward zero. The model compares the two complete assignments. It sees only the two equally sized word lists on each side. A page-frequency-only or fixed slot-position score is invariant under exchanging the two bodies. We also compared character-length similarity and character-bigram overlap, which can capture residual near copying. Inference withheld the entire 16-side block and neighboring blocks from fitting. These are editorial page blocks. The historical collation has not established that all conjugate leaves lie in the same block.

## Support and outcomes

| Historical source | Entries | At least 24 slots | Pages with two long entries | Pages surviving word screens | Page blocks |
|---|---:|---:|---:|---:|---:|
| BnF fr. 640 | 810 | 677 | 200 | 171 | 22 |
| Gerard | 854 | 645 | 4 | 3 | 3 |

| Source and comparator | Correct | Wrong | Abstained | Credit with half for a tie |
|---|---:|---:|---:|---:|
| French, associations | 94 | 56 | 21 | 61.11% |
| French, length | 68 | 72 | 31 | 48.83% |
| French, residual copying | 68 | 55 | 48 | 53.80% |
| Gerard, associations | 1 | 1 | 1 | 50.00% |
| Gerard, length | 0 | 2 | 1 | 16.67% |
| Gerard, residual copying | 2 | 0 | 1 | 83.33% |

The gate required at least 60% credit and a ten-point advantage over chance and both measured baselines. Neither real work passed. In 999 within-page exchanges of true and wrong partners, zero whole-work relabelings passed for either work. A stronger negative generated nonsense on the same pages using seven recurring entry templates plus draws from the work's vocabulary. It preserved the original entry lengths, unreadable positions and role sequence, then reran selection, training, baseline comparison and grading. On 170 assessable French-format nonsense pages the model got 95 right, 70 wrong and five ties. The whole-book nonsense panel missed the gate. All page outcomes and controls

On ten previously photographed eligible VAL sides we used red components in the marginal rail as physical locators. Each needed a unique nearby mapped first-word box, an agreed P0 paragraph start and line roster in both witnesses, and at least 24 recorded slots in each. This yielded 26 candidate marked openings. Seven sides had two or more, on **four distinct parchment sheets**, contributing 3, 2, 1 and 1 page offers. Color, geometry and transcript flags only entered this count. It is an upper bound for the lexical comparison. Unfilled stars, uncertain attachment, illegibility and subsequent spelling exclusions can reduce coverage. A thresholded red component and a machine-derived box cannot independently certify who owned an entry. Physical roster · [Earlier masked rail checks](../literature/notes/STAR_MARGIN_OPPORTUNITY_2026-11-26.md)

Five disjoint sets of French blocks supplied seven-page panels with that same grouping. All five real panels passed. They came from one work, and they are a subset of the whole-work comparison. One of five equivalently constructed nonsense panels passed as well. Gerard supplied no panel of this size. An arithmetic check enumerated all 128 ways of swapping partners on those seven pages. Between 13 and 29 relabelings per panel passed. Flipping partners jointly by block instead gave between two and four passes in 16 orientations. The small panel offers limited protection against a chance pairing or a recurring entry template. These reference counts describe the offers available, without assuming random manuscript page placement. Exact relabeling counts

**Next decision.** A credible extension needs an opening-to-body association that separates genuine entries from templates and residual copying at this sample size on another technical work. Alternatively it needs a larger set of independently attached same-page entries on distinct eligible sheets and a matched historical demonstration of discrimination at that size. This check supplies no new native word group, segmentation or meaning. No study ID or methods request issued.
