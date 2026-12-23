# Why three late exchanges still passed

All 52 exchanges reduced the admitted language model’s probability in both views. Three still beat every specified rival by at least ln(20) = 2.995732 nats in both views. The other 49 failed in **both** views. The available figures explain the decisions at the level of the mixture. They do not identify a responsible component key.

For each rival Q let ΔP = log P(authentic) − log P(altered) and define ΔQ analogously, using each continuation’s own given line starts. If the original margin is M, its altered value is M − ΔP + ΔQ. A positive ΔQ means the exchange also hurt the rival. The table gives **original margin / rival loss ΔQ / altered margin**, all in nats. Negative rival losses indicate improvements. Bold figures mark the smallest altered margins.

| Passage, swap | View | Model loss ΔP | Prefix copy | Prefix trigram | Prefix unigram | Other fitted language |
|---|---|---:|---|---|---|---|
| Guizot 2 (11,24) | IT | 60.184 | 30.81 / 73.35 / 43.98 | 36.08 / 52.21 / 28.11 | 49.42 / 17.63 / **6.87** | 97.33 / 25.35 / 62.49 |
| | ZL | 57.928 | 32.12 / 78.91 / 53.10 | 36.91 / 56.24 / 35.22 | 52.17 / 17.63 / **11.88** | 91.30 / 27.84 / 61.21 |
| Sallust 1 (8,17) | IT | 38.441 | 64.58 / −3.98 / 22.16 | 37.52 / 11.66 / **10.74** | 76.53 / 0.17 / 38.26 | 234.06 / −19.36 / 176.26 |
| | ZL | 36.464 | 64.67 / 0.59 / 28.80 | 44.23 / 9.73 / **17.50** | 79.70 / 0.17 / 43.41 | 204.96 / 3.48 / 171.97 |
| Sallust 2 (3,25) | IT | 49.469 | 78.26 / 21.49 / 50.28 | 56.60 / 17.71 / 24.85 | 52.19 / 2.36 / **5.09** | 136.84 / 10.95 / 98.33 |
| | ZL | 50.976 | 83.11 / 14.83 / 46.96 | 60.09 / 16.93 / 26.04 | 56.51 / 2.36 / **7.89** | 115.53 / −7.10 / 57.46 |

For Guizot 2, copying originally came closest. The exchange hurt copying more than the admitted model, so the limiting rival became the unigram. For Sallust 1 the trigram remained limiting. The IT copy and other-language rivals improved, but started too far behind to block the call. Sallust 2 came closest to failure: its IT unigram margin fell from 52.19 to 5.09, still 2.09 nats above the cutoff.

Among the remaining 49 exchanges, the smallest altered margin in IT was against the unigram on 44 and the trigram on five. In ZL it was against the unigram on 43, the trigram on five and copying on one. Counts below threshold by rival, allowing several failures per exchange, were 36/44/48/3 (IT) and 35/43/47/4 (ZL), in table column order. No qualifying swap existed for Sallust 0. The two views and multiple exchanges of a passage share evidence.

The independent arithmetic starts with the stored log P and four log Q fields, checks the 134 events and admitted language, reproduces all 416 authentic and 416 altered margins, checks each difference in the second algebraic form, and reproduces all 104 altered view decisions and 52 joint decisions. It preserves all limiting rivals in the event of a tie. The original scope and grades stand. Every pair, margin and limiting rival · [Reconstruction](../tools/paired_swap_margin_decomposition.py)
