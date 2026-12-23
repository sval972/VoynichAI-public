# Would a 78-card deck leave less variation between lines?

**The ideal effect is measurable. The missing step is identifying what counts as a card on the manuscript.** Both draw regimes under consideration use the same six rendering tables. E205 already excluded both as exact accounts of the archived TRAIN views under the ordinary table syntax. There is no independently enrolled mixture, table assignment or reset series to which the proposed dispersion statistic could transfer. Stop at the source and ideal-effect check. The general possibility that a writer reused a finite stock remains open.

## Source mechanism and nearest tests

Greshko’s pinned v2 Python source creates a newly shuffled deck for each nonempty input line. It refills the deck after exhaustion within that line. The six table counts are 28, 14, 11, 11, 7 and 7. One accepted unigram uses one card. A bigram draws one for its prefix and one for its suffix and advances both indices before checking for a forbidden collision. A rejected attempt consumes both cards. On the 10,000th failure the implementation emits the final attempt. Before encryption the writer groups letters with singleton probability 17/36 except at the end. The optional respaced output drops each internal space with probability 0.03. The number of visible groups can therefore differ from both plaintext letters and cards consumed. [Greshko, 2025](https://doi.org/10.1080/01611194.2025.2566408) · Pinned implementation, SHA-256 8a28fc7677a9a117ad79e8060b42059eb17069bea58d82ccf7ef1f0747ea06b7

E201 established canonical isolated-token decoding with the published tables. E203 demonstrated that a merged pair and an ordinary token can have the same visible output under legal draws. E205 measured the generous union of ordinary codeword concatenations. Even that union left 300 of 5,682 ZL strict and 913 of 14,251 IT strict archived occurrences unsupported in v2. The 10,000-failure emission exception was outside that ordinary syntax. It would require its own non-negligible rate and predictive treatment to motivate a revised historical claim. E237 normalized independent-draw emission probabilities and gave a two-card example of depletion. E238 compared enabled and disabled emission scores on supplied-key messages. E2359 challenged broad mechanism identification. None of these constitutes a held discrimination of deck regimes from ciphertext alone. [E201](E201_NAIBBE_TABLE_DECODER_REPORT.md) · [E203](E203_NAIBBE_ENCODER_REACHABILITY_REPORT.md) · [E205](E205_TRAIN_NAIBBE_COMPATIBILITY_REPORT.md) · [E237](E237_IID_CODE_EMISSION_QUALIFICATION_REPORT.md) · [E238](E238_IID_EMISSION_KNOWN_KEY_REPORT.md) · [E2359](E2359_CHALLENGE_RESULTS.md)

## Size of the ideal effect

For a **fixed prefix of n known draws** from a fresh deck, the count of a table with proportion p has independent-draw variance n p (1−p). Drawing without replacement multiplies this by (78−n)/77 for n up to 78. Each pair of draw indicators has covariance −p(1−p)/77. The same multiplier applies to the expected Pearson sum over six table counts, taking the independent-draw mean of 5 to 5(78−n)/77. Beyond one deck, complete packs have fixed counts and only the final partial pack varies. These calculations apply before ambiguity rejection and with known draw count. Conditioning on an accepted output length can change the draw distribution.

| Actual draws in line | Finite variance / independent variance | Reduction |
|---:|---:|---:|
| 4 | 74/77 | 3.9% |
| 8 | 70/77 | 9.1% |
| 13 | 65/77 | 15.6% |
| 20 | 58/77 | 24.7% |
| 26 | 52/77 | 32.5% |

The released geometry provides 150 lines of 4–13 visible groups on nine physical leaves. To illustrate scale, take each published length L and explicitly posit n = round(55 L/36) known draws, ignoring merges, retries and the end-of-line truncation. The factor is one plus the nominal bigram probability. The average is 12.92 draws. Across the 150 lines the ideal mean Pearson sum is 4.226 under the deck, against 5 under independent draws. If all 150 lines restart independently and their six table counts are observed exactly, the independent-draw standard error is 0.257. The difference is 3.01 such standard errors. This is an illustration under stated counts, not a measured power or an estimate of obtainable manuscript precision. The per-line independent multinomial variance used here is 10(n−1)/n + (Σ1/p−36)/n. Previously released geometry

## What a result could change

A successful simulation with this renderer could identify the sampling regime of a known implementation. Changing from without-replacement to with-replacement draws cannot add an ordinary word to the renderer’s permissive syntax. E205’s unparseable ordinary forms therefore bear equally on both exact-book regimes. Choosing only parseable forms after seeing them discards unknown draws precisely where counts and rejected attempts matter. An unrestricted alternative rendering can erase all table identity, for example by giving a letter the same output in all six tables. A finite deck by itself then supplies no unique ciphertext-only variance prediction.

The missing evidence is an **independent mapping of visible classes to card choices on a defined set of complete lines**, with a justified reset boundary and a prespecified way to account for misread, rejected, merged or otherwise unobservable draws. An independently documented alternative rendering that preserves an observable distinction would also change the decision. The existing work provides neither. No simulation books, native parse, cutoff, new registration or manuscript score were produced. The favorable ideal calculation is a reason to revisit the mechanism if that evidence appears.
