# E1723 — The pooled clock helps, and opposite-category transfer remains unresolved

## In plain language

We tested whether a rule for the length of an internal i run
works across manuscript groups marked Currier A and B. One
version learned from both categories, one from the matching
category, and one from the opposite category. All shared the
other spelling and page-copying rules. We compared words of
exactly the same length.

The pooled clock improves average forecasts over the stationary
baseline in both transcriptions. Using a matching-category clock
does better than using the opposite category on the combined
sample, but does not clearly beat pooling. In both transcriptions,
the gain from training on A and testing on B is uncertain. The
original criteria therefore establish neither general transfer
nor a need for separate clocks.

The strongest fitted difference is how often a run reaches two
i signs. The next test will give both rivals one category-specific
parameter and ask whether the useful distinction is reaching
two or continuing after two. The annotations can track section,
writer and vocabulary composition. They establish no cause,
historical unit or word meaning.

## Frozen evidence

`UNRESOLVED`. Equal-group bits per word given exact width,
paired group ranges with category sizes fixed in KNOWN.

| View | COMMON − BASE | OTHER − BASE | OWN − COMMON | OWN − OTHER |
| --- | ---: | ---: | ---: | ---: |
| ZL | +.053016 [.029937, .075643] | +.042237 [.017488, .066181] | +.002466 [−.004120, .008897] | +.013245 [.000415, .025665] |
| IT | +.043980 [.021468, .075523] | +.025991 [.006026, .051926] | +.007107 [−.000172, .015164] | +.025096 [.011296, .040426] |

The known-label samples contain 4,678 words in 39 ZL groups
and 12,481 words in 42 IT groups. Internal-i support is 170/681
for A/B in ZL and 466/1,803 in IT, across 23/15 and 26/16 groups.
All support gates pass. Unknown or mixed groups retain only
COMMON and BASE scores. OTHER − BASE is +.054373 and +.045411
in A with positive lower endpoints. In B it is +.022819
[−.017950, .066529] and −.005566 [−.031873, .018194].

Fitted probability of reaching two signs in A is .74–.80 ZL
and .78–.82 IT. In B it is .60–.66 and .56–.60. The fitted
continuation probabilities after two have smaller or overlapping
ranges. These are estimates from adaptive TRAIN. Correlated
witnesses and annotation provenance limit the claim. No
generation assessment or certified intermediate breakthrough.

## Verification and closure

Every eligible locus matched its exact witness, page, group and
fold in the archived frame. `AUDIT_PASS`, maximum difference
1.421e−14. The two phases took 10.80 and 11.48 seconds,
under 131 MB. Four exact derived TRAIN passes closed. No raw,
outside, image or protected access.
[Protocol](../experiments/E1723_CURRIER_CLOCK_TRANSFER_PROTOCOL.md)
and closure.
