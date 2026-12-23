_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Whole-row blank widths · Feasibility decision

**21 December 2026 · Stop this proposal.** After the structural order check there are at most **23 disjoint opposite-response pairs**, below the required 25. Removing one gathering leaves only four contributing sheets, below five. Independent failures on invented pages also rule out the proposed procedure. No photograph was opened and no manuscript association measured. No registration, review or change to an earlier result.

## The question and the independent stops

When an editor marks five certain spaces and one doubtful space, could the sixth widest internal blank help predict whether another editor keeps that extra space? Comparing two rows with the same number of certain spaces avoids finding a particular pair of signs or using the editors' boxes around a gap. It still requires identifying the entire row. An unrelated wide blank could give the correct count for the wrong reason.

* **Order and sample.** [Census and eligibility](whole_row/COVERAGE.md). The 645 initial ZL rows allowed up to 207 disjoint pairs before checking IT. Exact nested readings left 37 pairs on 20 sheets. That broad count includes structurally unsuitable faces. With complete ordinary rows, consecutive numbering and matching recorded order, only 23 pairs on nine sheets in five gatherings remain. One gathering supplies 14 pairs. The restricted text-only and marginal-star frame gives 17 pairs on six sheets in two gatherings, all from marginal stars. Structural agreement is itself only a ceiling on correct physical order.
* **Safe exposure.** A unique catalogue reference does not certify an isolated, upright, complete face. None of the 102 candidate faces has an established whole-frame safety and order certificate under this check. Nothing about the adjacent material is inferred. Both access and correspondence remain unresolved even apart from capacity.
* **Ideal discrimination.** [Calculation and counterexamples](whole_row/BOUNDS.md). With 35 opportunities, a detection probability of .85 for true gaps and .04 otherwise, the chance of six or more large blanks is .462881 at five true spaces and .715973 at six. The binary comparison earns .626546 with half ties. Six maximizes binary threshold credit in this example. Directly comparing sixth widths has expected credit .639832 with the specified integer widths. If the extra space is weak, the signal shrinks. These are invented parameters.
* **Actual engineering test.** The clean condition passed. Tilt and overhanging strokes missed both track identification and total credit. Repeated touching shapes missed total credit even with 99 correct row pairs. Both negative samples passed the specified limits. The exact benchmark still shows that more opportunities can bias the count under equal gap numbers. A single small control run cannot rule out that risk.

## One frozen six-condition challenge

[Generation and masks](whole_row/CHALLENGE.md) · Full summaries · Checksummed receipts · [Independent audit](../tools/whole_audit.py)

The finder received only grayscale pixel arrays from 600 distinct invented pages, 100 per condition, in randomized order. It had no target locations, number of rows, markers, answer, text, shape templates or requested rank. It returned all tracks and internal blank runs. The grader applied the common sixth rank. The primary score requires correct row identities, with every lost, ambiguous or wrong pair charged zero. Ties receive half. The upper bound credits all missing pairs fully. The resampling range is the middle 95% of 2,000 whole-page resamples of the lower score per condition.

| Condition | Both tracks correct | Wins / ties / losses on correct pairs | Missing or wrong | Lower–upper credit | Resampling range |
|---|---:|---:|---:|---:|---:|
| Clean | 100 | 52 / 21 / 27 | 0 | .625–.625 | .535–.705 |
| Tilt and overhang | 76 | 30 / 27 / 19 | 24 | .435–.675 | .350–.515 |
| Repeated and touching | 99 | 33 / 46 / 20 | 1 | .560–.570 | .490–.630 |
| Damage or spurious row | 0 | 0 / 0 / 0 | 100 | 0–1 | 0–0 |
| Five versus five | 100 | 37 / 31 / 32 | 0 | .525–.525 | .445–.605 |
| Five versus five, longer nominal high row | 100 | 34 / 25 / 41 | 0 | .465–.465 | .375–.550 |

Positive requirements were at least 90 correct pairs and at least .60 credit in each of the first three rows. The negatives required both bounds in [.40,.60]. The damage condition was stress only. Its resampled lower score is always zero because every pair is unresolved, leaving the entire unit interval possible. Exactly one correctly measured target in the repeated condition had fewer than six runs and received width zero. No missing row was assigned a measured zero.

### What changed between rendering and scoring?

Latent credit uses the sampled widths. Isolated credit uses the central band of the rendered row alone before damage. Reference credit uses the known center and tilt in the delivered page, including interference, with erased rows lost. Ordinal credit trusts equal row counts without validating identity and charges unequal counts zero. Movement counts compare the automated result with latent widths on correctly identified pairs only. Paired ranges compare the full lower score with the latent score under the same page resamples.

| Condition | Latent | Isolated | Reference | Ordinal | Width pair / decision changed | Paired difference range |
|---|---:|---:|---:|---:|---:|---:|
| Clean | .610 | .610 | .610 | .625 | 53 / 20 | −.030 to +.060 |
| Tilt and overhang | .620 | .620 | .545 | .440 | 48 / 28 | −.270 to −.100 |
| Repeated and touching | .605 | .570 | .570 | .560 | 82 / 43 | −.130 to +.030 |
| Damage or spurious | .700 | .700 | .250 | .090 | no correct pairs | −.770 to −.625 |
| Five versus five | .495 | .525 | .525 | .525 | 38 / 14 | −.005 to +.065 |
| Unequal lengths | .485 | .470 | .470 | .465 | 43 / 13 | −.065 to +.030 |

On tilted pages the reference fell before any automatic track choice. Of 701 intended tracks, 684 had unique center matches, but 87 of those occupied a different ordinal. The finder returned 721 tracks, 37 unmatched and four bands spanning multiple nominal row bands. Row count disagreed on 22 pages. On two more the target identity was wrong despite equal counts, including one untied decision. In the repeated condition 685 of 689 centers matched. Four detections were unmatched and one wrong target pair produced a definite decision. There were no detected splits or ambiguous center matches in the challenge. Separate fabricated fixtures exercised those cases. Clean and both negative conditions had all centers verified.

Erasing one target alone caused 40 count mismatches. Adding one spurious track alone caused another 40, even though the true targets remained visible. On the 20 pages with both changes, the total matched every time and no pair was valid. Fourteen apparent decisions were untied, six apparently correct. Across the damage arm 60 true tracks lacked matches and 320 surviving matches changed ordinal. Aggregate counts of 716 intended and 716 detected conceal these errors.

### Correspondence and custody

The [monotone solver and proof](whole_row/BOUNDS.md) show why separate possible positions for two rows can give impossible combinations. Two independently anchored endpoints can force a single decision even with many assignments. Conversely, at equal counts a single loss and a single insertion can leave a target unassigned in six of nine legal alignments. Preserve the original denominator and evaluate extrema jointly across compatible assignments. A guessed row never earns validation from agreeing with an editorial answer.


## Checkpoint and scope


For inspection only, run the following commands from the project root. None performs manuscript intake, generation or scoring of a new challenge.

```
python -I -B -S tools/check_whole_order.py
python -I -B -S tools/whole_opposition.py test
python -I -B -S tools/whole_math.py
python -I -B -S tools/whole_embeddings.py
python -I -B tools/whole_verify.py
python -I -B -S tools/whole_audit.py
python -I -B tools/whole_challenge.py verify
```

The auxiliary checks initially had a duplicated invented database key, a negative-index binomial at an impossible anchored deletion, and a missing import in a separate enumeration. These were fixed in the checks. An exploratory printed summary also requested an absent zero-count section key. The complete section sums reconcile. No live census or challenge was repeated. All 12 pulses were sealed in about 13 seconds, with about 2 MB of receipts. No pending ID or gate.
