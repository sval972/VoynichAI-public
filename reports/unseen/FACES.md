# Can opposite orientations be balanced within a gathering?

21 December 2026 · Metadata only. **One matched block at most.** Even perfect labels would yield just one binary contrast. With an ideal fair binary assignment the finest attainable one-sided tail is 1/2. Actual informative support could be zero. No trait evaluated.

The [five-sheet design](../PLANT_SWAP_DESIGN.md) exchanged two leaves on one sheet. The [earlier 44-word comparison](../PHASE1_HERBAL_WORD_FIELD_ADMISSION.md) matched sheets on a different set of ordinary lines. The [flower planning count](../repeat_allocation/FLOWER.md) used the blue study’s 28 paired leaves and allowed either orientation. None answers the present within-gathering balance question.

The [counter](../../tools/unseen_faces.py) used the verified 80 herbal sides and E2412 local usable position counts after the 74-group check. Both hand attributions agree on all 80 sides. Of 41 leaves, two lack a face. All other pairs agree within leaf on split, hand and variety. For 24 leaves each reading falls below 44 words on at least one side, possibly different sides. Four more fall short in ZL alone. This leaves **11 leaves on 9 sheets in 5 gatherings**, at most nine separate sheet decisions before balancing.

|Gathering|Eligible leaf counts by hand / variety / original split|Sheets|Maximum blocks|
|---|---|---:|---:|
|3|2 of 1/A/train and 3 of 1/A/validation|3|1|
|4|1 of 2/B/train and 1 of 1/A/validation|2|0|
|5|1 of 2/B/train|1|0|
|6|1 of 2/B/train and 1 of 1/A/validation|2|0|
|7|1 of 1/A/train|1|0|

In gathering 3 two sheets can each supply either split and the third only validation. Counting the two training leaves and two validation leaves as separate blocks would reuse a sheet. All four ways to select one leaf per sheet yield exactly one possible pair. Within a matched stratum of m sheets the maximum is floor(m/2) before knowing any orientations. Direct enumeration of compatible two-sheet edges with no repeated sheet confirms the maximum and every deletion. Even after losing any one sheet, **reselecting** leaves permits at most one and can still reach one under favorable labels. Choosing validation throughout also retains two compatible sheets. Losing a member of an already fixed block without rematching can leave zero. Full count and omissions.

If the distinguishing state occurred only on rectos, no opposing pair would exist. A text rule favoring rectos could look successful without any drawing information. Opposing orientations cancel a constant face preference in a balanced contrast. They cannot remove unequal writing area or changes in face style associated with the drawing. One gathering cannot establish transfer across production settings. No image, label, word identity, historical key or registration used. Retain the hold.

Read back with `python -I -B tools/check_development_groups_20261220.py` followed on success by `python -I -B -S tools/unseen_faces.py check`. Tests compare both algorithms on 364 invented layouts through five sheets, plus short, missing, duplicate and mismatched faces.
