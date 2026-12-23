# E2435 | Which earlier spelling looks closer?

22 December 2026 · Exploratory development · **Retire this comparison, including reversal.** When two equally long words on the preceding row were plausible donors, matching the nominal start gave too little improvement over matching the word number. The two editions also disagreed on robustness.

[Prior comparisons and plan](ordered/PLAN.md) · [Counts, effects, omissions, artificial controls and geometry](ordered/A.md) · Audited receipt

## What was compared

After checking 2,135 IT and 1,283 ZL successive joins, keep interior words with certain divisions. Count every earlier letter and separator as one unit. A lower word needs a usable word of the same ordinal above. Discard 822/345 nearest-start ties and 6,682/3,137 agreements. Of the 4,979/2,042 remaining disagreements, only 980/413 offered two equally long donors. These spanned 697/317 joins and 13 gatherings in each edition. The underlying opportunity screen was already exposed.

Similarity is one minus edit distance divided by the longer length. Average differences within physical sheets, then equally across sheets, including ties. These are normalized units. A reduction in raw edits can differ in sign after normalization.

|Edition|Sheets|Near / ordinal similarity|Gain|Near win credit|Worst sheet / gathering deletion|Inclusive disruption|
|---|---:|---:|---:|---:|---:|---:|
|IT|42|.26008 / .25730|+.00278|50.33%|−.00935 / −.00873|90/200|
|ZL|34|.30613 / .26777|+.03836|54.75%|+.02134 / +.02357|13/200|

Both missed +.05 and the 10/200 rank limit. IT also failed both omissions. Shuffle donor words among usable same-length slots on the same row, reusing the assignment across choices and leaving lower strings intact. Of 5,569/2,272 such slots on contributing upper rows, 4,032/1,623 could change spelling. Between 2,408–2,606 and 943–1,062 changed per draw respectively. No tied draws. An independent edit-path computation and replay of all 398 permutations agreed.

The 289 common choices on 29 sheets gave +.02458 and +.03137. The nearer donor won more when earlier than the same ordinal. At recorded passage ends the gains were negative. Removing the five largest positive lower-row contributions and rebuilding weights left −.02625 and −.01371. Five was a descriptive concentration check selected in implementation before scoring. Near exact matches were only 1.15% and .86%. The absolute gain ceiling from equal upper lengths n, lower length m and donor distance d is min(d,m)/max(n,m), by triangle inequality and the range of allowable edit distances. Its sheet averages were .553 and .514. No diagnostic changes the decision.

## Independent position check

The pinned 115-page map passed ownership checks. With constant separator width from zero to two and common upper indent from −1 to +1, only 308/146 choices kept the same strict winner at all four corners. Midpoint inequalities are affine. Checking distances to all starts independently agreed. There were 513/254 row-disjoint joins overall and 233/116 under this restriction. An unbroken chain offered a nonadjacent earlier row with both donor slots usable for 887/261 choices. Both rows had ordinary pitch proxies on 366/150 choices. Just 101/27 combined ordinary proxies, robust choice and earlier opportunity, including 80/24 disjoint joins. The table separates red flags, large gaps, ambiguous rows, tops and missing coverage. No sham words were scored. Variable advances can reverse the winner even at a fixed separator width. No physical starts were observed.

Each reading and the joint rule passed 20/20 planted cases and 0/20 independent cases. A single shared page stream also passed 20/20 without consulting the preceding row. The nominal coordinate can reward a shared pattern alone. Neither the result nor its artificial sensitivity establishes copying or word identity.
