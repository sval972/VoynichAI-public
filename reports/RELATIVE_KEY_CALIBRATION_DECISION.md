# A change of genre sometimes looked like a change of two signs

The reader recovered the exact planted swap on five of six Arabic biblical blocks and all six Latin biblical blocks, with zero false changes on their unchanged twins. Moving to medical Arabic and scholastic Latin produced false changes in **two of six** and **one of six** unchanged blocks respectively. That meets the frozen stopping condition in both traditions. Park the proposed Currier rekeying comparison. [Freeze](RELATIVE_KEY_CALIBRATION_FREEZE.md)

## How much text was available?

Using the protected development widths, Currier A supplied 25 sheets and B supplied 15 disjoint sheets. Alternating sheets supplied the following A fit/held and B fit/held counts. IT had 389/545 and 1,090/794. ZL had 440/473 and 1,046/755. A had 20 herbal sheets in Hand 1, three pharmaceutical and one text-labelled T in Hand 1, and one stars sheet in Hand 3. B had six stars sheets and one herbal sheet in Hand 3, and three herbal, one T and five biological sheets in Hand 2. One B sheet contributes to two sections. The only repeated hand/section cell across A and B was Hand 3/stars, one sheet against six. IT and ZL describe overlapping physical material. Only the historical arm used sign identities. Sheet counts and original section codes

Each historical fit had 350 A and 1,000 B tokens. Separate validation passages had 450 A and 750 B tokens. Six nonoverlapping stretches in each source supplied six paired challenges. The four biblical books were Genesis, Exodus, Numbers and Deuteronomy in each tradition. Genesis/Exodus set the refusal thresholds. Numbers/Deuteronomy supplied the within-genre test. Cross-genre tests reused the same Numbers passages, paired with separate stretches of a single Ibn Bayṭār edition or of the Latin ITTB scholastic corpus. Passage allocation is disjoint by token ordinal within each source. These are text blocks from the same works and editions, with no independent parchment or author replication. The script used the E055 Arabic letter and Latin expanded-ligature views and the earlier medical/ITTB adapters, with provider TRAIN only in ITTB. Source records · [Reader and allocations](../tools/relative_key_challenge.py)

## Exactly which two signs changed?

Each row below describes six unchanged and six swapped B passages with exactly the same underlying words. The two secret signs had the closest relative frequencies among the ten most common in A fitting. The reader had shared anonymous handles between A and B. It tested each adequately observed swap against identity and validated its choice on new passages. A wrong swap is a released change that names the wrong pair. A refusal leaves the observed signs alone. Both readers had the same train/validation split and their own threshold from the six unchanged calibration blocks.

| Source comparison | Reader | Exact swap | Wrong swap | Refused swap | False changes on unchanged twin |
|---|---|---:|---:|---:|---:|
| Arabic biblical | Letters and pairs | 5 | 0 | 1 | 0/6 |
| Arabic biblical | Frequencies | 1 | 2 | 3 | 3/6 |
| Latin biblical | Letters and pairs | 6 | 0 | 0 | 0/6 |
| Latin biblical | Frequencies | 2 | 1 | 3 | 1/6 |
| Arabic medical | Letters and pairs | 3 | 1 | 2 | 2/6 |
| Arabic medical | Frequencies | 1 | 2 | 3 | 3/6 |
| Latin scholastic | Letters and pairs | 6 | 0 | 0 | 1/6 |
| Latin scholastic | Frequencies | 1 | 0 | 5 | 0/6 |

**Held unfamiliar words.** On B validation word types unseen in its fitting passage, letter pairs recovered 2,139/2,612 complete Arabic medical bags, compared with 1,750 for keeping the signs unchanged and 1,722 for fitting by frequency. The corresponding Latin counts were 1,702/1,702, 749 and 859. Counting each new type once per block gives Arabic 1,839/2,229, 1,470 and 1,458, and Latin 1,163/1,163, 504 and 587. Under an unchanged cross-genre key, the pair reader damaged 160 previously correct Arabic held occurrences and 30 Latin occurrences. Every incorrect correction counts even where a common sign occurs in several words. The score grades the unordered letters of a word.

The extra full-alphabet stress test deranged every fitting sign. The unrestricted pair reader released a change on 4/6 and 5/6 within-genre blocks (Arabic and Latin), and 2/6 and 1/6 cross-genre blocks. Zero complete derangements were inverted exactly. Refusal and alternative mappings, candidate counts, fitting ties, validation gains and top-ten-only derangement controls are preserved for each block. The six panels do not establish a population detection rate. E2279's matched-frame spelling difference and the earlier cross-book key recovery stand. Complete scores · [Independent tabulation and twin checks](../tools/check_relative_key_results.py)

**Implementation correction.** The first encoding drew opaque handles from an enumeration including held characters. This could influence a tie. The corrected encoding assigns each character a salted handle independently, preserves the same handles within twins, and derives the candidate stock on fitting text alone. The recovery and acceptance rules stayed fixed. The full-alphabet stress arm was added after the first run. Neither implementation supports interpreting a native spelling difference as a recovered change of key. First encoding preserved
