# B · What can two ranges imply? Invented times only

Let M be any integer on an unbounded calendar. Assume P(11≤M≤30)=a=.68 and P(4≤M≤38)=b=.95 on the **same** distribution. Let use be U=M+D with l≤D≤r. No independence needed. For a given cutoff t the sharp range for P(U≤t) is

* Lower L(t−r), where L(z)=0 before 30, a on 30…37, b from 38 onward. If r is unbounded the lower bound is always zero at finite t.
* Upper R(t−l), where R(z)=1−b before 4, 1−a on 4…10, 1 from 11 onward.

P(M≤t−r) ≤ P(U≤t) ≤ P(M≤t−l). The inner block, outer remainder and two tails carry a, b−a and 1−b. To attain the upper bound put these masses at 11, 4 and a sufficiently early year with delay l. To attain the lower put them at 30, 38 and a sufficiently late year with delay r, or take a finite delay past the cutoff. This proves pointwise sharpness. One law per extreme can attain all bounds on any finite window. No proper law attains either full infinite envelope since every CDF tends to zero on the left and one on the right.

|t inclusive|No delay (= material)|Fixed 8|0 to 8|No finite cap|
|---|---|---|---|---|
|≤3|0–5|0–5|0–5|0–5|
|4–10|0–32|0–5|0–32|0–32|
|11|0–100|0–5|0–100|0–100|
|12–18|0–100|0–32|0–100|0–100|
|19–29|0–100|0–100|0–100|0–100|
|30–37|68–100|0–100|0–100|0–100|
|38–45|95–100|68–100|68–100|0–100|
|≥46|95–100|95–100|95–100|0–100|

Percentages are exact here. The [enumerator](../../tools/material_ranges.py) checks both neighbors of each breakpoint and distant cutoffs, by forming possible indicator contributions separately and enumerating their products. With a cap of eight, 68% or more must be in 11…38 and at least 95% in 4…46 by inclusion of the corresponding material events. One cannot difference two pointwise envelope values as though the two extrema always occurred under one distribution.

**Two witnesses to the ambiguity.** Put 68%, 27%, 5% at 11, 4, 0 with no delay, or at 30, 38, 100 with delay eight. Printed ranges carry the same masses. The probability of use by 20 is 1 or 0. Even requiring each printed endpoint to carry positive mass would allow arbitrarily close approximations by moving tiny shares within each stratum.

**If probability labels are rounded** to whole percent with halves upward, a∈[.675,.685), b∈[.945,.955). The same formulas give exact pointwise bounds over all such laws by substituting the two lower endpoints. Both extrema are attained at each finite t under these assumptions. In contrast, the inner mass has supremum .685 and no maximum. Outer remainder has infimum .260 and supremum .280, neither attained. Total tail mass lies in (.045,.055]. This does not imply endpoint years were rounded in any particular way.

**If only envelopes are reported**, suppose each unknown set lies inside its printed interval and the coverage refers to the set. Then the full spans have at least the stated masses and at most 1, with the inner span no heavier than the outer. Do not assign exactly 27% to the outer remainder. The same CDF inequalities hold and are sharp in closure, since the preceding witnesses remain possible or can be approximated with tiny endpoint masses. For example allow an inner two-piece set {11,30}, an outer set {4,11,20,30,38}, and allocate .68 over 11 and 30, .27 over 4,20,38, .05 elsewhere. Mass inside the inner envelope can exceed .68. If the figures apply to the continuous spans themselves the original equalities hold regardless of internal gaps. If only coverage labels of procedures are known there need be no conditional masses at all.

**Distinct analyses** supply no joint distribution. Under each separately use a single interval [p,q] with stated mass m. Lower is m from q+r onward for finite r and zero earlier. Upper is 1−m before p+l and one thereafter. Never subtract the probabilities across analyses or require nesting of their supports. None of these calculations assigns a probability to an actual object.
