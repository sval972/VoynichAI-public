_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E2118 — Historical expansion leaves extra stopping value equivalent in the two-cut test

## In plain language

We took written and expanded versions of the same
edits that kept each word the same length were applied.
In each version we joined the words and asked which
of two possible spaces was the recorded one. The two
options used the same signs and lengths.

Expansion barely changed how much the longer stopping
context helped choose the recorded space. The change
was within the pre-set tolerance. The simpler one-sign
cut model did get worse after expansion. Both observations
can coexist. A change to written signs can weaken the
basic cues at a space, while the extra benefit of using
more history stays similar. The test concerns this
readable edition and a choice between two cuts. Next we
will distinguish one-sign start and stop cues from
evidence about adjacent sign combinations in Voynich.

## Frozen results

**EQUIVALENT** for expanded-minus-written ADD_STOP,
the extra stopping context at fixed longer sign choice.
The .00823-bit change and interval [−.00244,.01842]
remain inside the .02 equivalence margin, including
all deletions. Primary support is 2,977 edited pairs
in 123 page events. One edited word may belong to
two adjacent pairs, so the number of pairs can exceed
the number of edited words. Weight original page
events equally and retain fixed paired 2,000-draw
ranges and all deletions.

The LOCAL_CHANGED panel is 2,228 pairs in 123
events. Its ADD_STOP change stays open. Exact
fitting-stock counts retain a 522-pair companion
in 115 events, and its ADD_STOP also stays open.
ONE minus FAIR falls in all three cohorts. TWO
minus FAIR declines in the two companions and its
full paired decline stays open under the all-deletion
guard. These are changes in performance, with
explicit levels for the written and expanded versions.
Each binary option preserves the full unspaced tape
and the two exact lengths. Neither a new width fit
nor a change of width order can add to the paired
difference within a law.

| Roster | Contrast | Written | Expanded | Change [range] and decision |
| --- | --- | ---: | ---: | ---: |
| EDITED | ADD_CHOICE | 0.06336 | 0.06993 | 0.00656 [-0.00414, 0.01749] EQUIVALENT |
| EDITED | ADD_STOP | 0.02252 | 0.03076 | 0.00823 [-0.00244, 0.01842] EQUIVALENT |
| EDITED | ONE_OVER_FAIR | 0.82029 | 0.79554 | -0.02475 [-0.04309, -0.00540] NEGATIVE |
| EDITED | TWO_OVER_FAIR | 0.93928 | 0.91736 | -0.02193 [-0.03470, -0.01088] OPEN |
| EDITED | TWO_OVER_ONE | 0.11899 | 0.12182 | 0.00283 [-0.01784, 0.02068] OPEN |
| LOCAL_CHANGED | ADD_CHOICE | 0.06978 | 0.07788 | 0.00809 [-0.00614, 0.02266] OPEN |
| LOCAL_CHANGED | ADD_STOP | 0.02630 | 0.03792 | 0.01162 [-0.00158, 0.02514] OPEN |
| LOCAL_CHANGED | ONE_OVER_FAIR | 0.83998 | 0.80443 | -0.03554 [-0.05938, -0.01046] NEGATIVE |
| LOCAL_CHANGED | TWO_OVER_FAIR | 0.96835 | 0.93862 | -0.02973 [-0.04687, -0.01627] NEGATIVE |
| LOCAL_CHANGED | TWO_OVER_ONE | 0.12837 | 0.13418 | 0.00581 [-0.01994, 0.02990] OPEN |
| STOCK_MATCHED | ADD_CHOICE | 0.07859 | 0.09783 | 0.01924 [-0.00820, 0.06075] OPEN |
| STOCK_MATCHED | ADD_STOP | 0.05196 | 0.03762 | -0.01433 [-0.04048, 0.00955] OPEN |
| STOCK_MATCHED | ONE_OVER_FAIR | 0.69958 | 0.64944 | -0.05014 [-0.09459, -0.01504] NEGATIVE |
| STOCK_MATCHED | TWO_OVER_FAIR | 0.85893 | 0.83091 | -0.02802 [-0.05043, -0.00906] NEGATIVE |
| STOCK_MATCHED | TWO_OVER_ONE | 0.15936 | 0.18147 | 0.02212 [-0.00966, 0.05857] OPEN |

The previous E2099 whole-word stopping calculation
uses a different outcome. Its large increase does
not establish that the true gap improves relative
to a second possible gap. E2118's earlier and
updated word scores share the same fit while the
paired comparison competes against an explicit
other cut. This result supplies a calibration for
one documented orthographic intervention. It makes
no language identification or certified intermediate
breakthrough for Voynich.

## Source scope and verification

Gunnar Johansson, Menota v0.9.9, CC BY-SA 4.0.
59,158 accepted and 4,068 excluded original records.
The E2099 complete-line roster gives 1,689 lines,
25,839 noninitial words and 123 page events.
The pair count preserves 25,716 neighboring
page-tape positions before screening original roles.
There are 4,944 inadmissible roles, 3,236 short-width
and 3,181 equal-width pairs. 11,378 eligible
width pairs are unchanged and 2,977 are edited.
Among edited pairs 749 keep both four-sign cut
neighborhoods exactly, leaving identical scores.
1,478 keep both two-sign neighborhoods, where
ONE is invariant.

Independent full weight and cancelled local odds
agree. Both exact aligned data passes close.
Native 3.522/4.393 s, 370,471 decoded bytes and
maximum numerical difference 1.776e−14.
Entire fitted and held page scope, stable-boundary
guards, result hashes and paired effects independently
verify. 84 regressions and the full invented archive
pass. No earlier result body, document source, raw
edition, image, protected data, other historical
archive or Voynich data. No native repair.

[Protocol](../experiments/E2118_HISTORICAL_WIDTH_ORDER_CUT_PROTOCOL.md) |
Closure |
[Earlier whole-word result](E2099_HISTORICAL_CONTEXT_INTERVENTION_REPORT.md)
