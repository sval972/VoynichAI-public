# E1859 — Do familiar-word fusion probabilities predict complete endings?

## Bounded decision

1. Select a normalized complete-word forecast after E1857 and E1858. Arbitrary cuts can cover a majority of unfamiliar finals, but an observed fitting sequence or documented restored break is rare. A productive fusion mechanism must allocate probability to the observed spellings, including ambiguous cuts, rather than merely list possibilities. Independent complete-token fusion and fusion of contiguous fitting sequences assign very different weights to those possibilities. Compare them with E1842's open-support shared spelling baseline.
2. Park additional cut counts or recorded spacing subsets. E1857 and E1858 already separate arbitrary capacity from documented realization.
3. Park new historical or protected inputs. Use eligible TRAIN only.

One exact E008 derived TRAIN pass per phase. Literal SHA history UNKNOWN within coverage, manually reconciled with E008, E1165, E1842 and E1857–58. No raw, protected, images, historical payload, outside source, old result payload or native retry.

## Same information and normalized laws

Use every strict noninitial literal EVA word. Each law receives the active literal width, original role and retained line geometry. Fitting uses the same original noninitial words and physical folds for all laws. Actual first words can veto a novelty label only. Preserve both witnesses. No paired STA1 width oracle or decoding equivalence is assumed.

BASE is the existing E1842 SHARED law at the supplied width. Use the same fitting alphabet with one unseen sign bucket. For a width L, FUSE draws two or three independent complete words from the fitting empirical token distribution and conditions on their total width L. Sum all possible cuts of the resulting word. Normalize using the exact convolution of fitting width counts. SEQUENCE uses the empirical distribution of complete contiguous two- and three-token sequences on fitting lines, also conditioned on total width. The pieces never cross a recorded line boundary. In each case choose two versus three with equal probability among counts having positive width support in both sources. If neither is supported use BASE. This keeps the component count budget common. Neither law requires an original word to have a unique split.

FUSE and SEQUENCE each mix their component distribution with the same BASE, at final slots only. Estimate one mixture weight per law and outer physical fold. Leave the outer fold untouched, then predict each remaining physical fold from the other three. Choose the weight giving the best equal-group score on all inner final words from the fixed grid 0, 1/16, 1/8, 1/4, 1/2, 3/4 and 15/16. Take the smaller weight within 1e-12 bits of the best score. Refit the component tables on all four outer fitting folds and score every held word. Neither the label of a held word as novel nor any earlier held spelling enters a probability. Nonfinal predictions are exactly BASE in both mixtures.

## Held decision and joint adequacy

Primary is complete held literal word score on novel finals, using E1842's all-strict other-fold novelty veto. Require 25 groups and 200 novel finals per witness. A preferred mixture must beat BASE and the other mixture by .025 bits per complete word in full and every group deletion with positive lower endpoints on 2,000 group draws. Require the same winner in both witnesses and a full all-final score no more than .025 below either rival. Report all-word, all-final and novel-final results separately.

Simulate 19 cohorts per law and witness, with E1842's supplied width and role geometry. Reuse its diagnostics and tolerances for final novelty, cross-line exact equality between roles and within-line adjacent one-edit rate. Require observed values inside each 19-cohort range and medians within .05, .003 and .005 respectively for joint adequacy. A score win is separate from generation adequacy. Without a winner or full adequacy, preserve the limitations of these laws. No test identifies an actual lost space, a language or meaning.

Qualify normalized whole-word probabilities by exhaustive owned enumerations, convolution and sequence independent checks, nested-fold isolation and missing-family control, and both native-size invented phases. CPU expected under two minutes per phase after qualification. Hard 300 seconds, 512 MiB and 16 MiB output. Checkpoint each outer fold and each simulated cohort. Preserve partials and retire unused passes after failure.
