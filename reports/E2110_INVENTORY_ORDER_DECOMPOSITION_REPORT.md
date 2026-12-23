# E2110 — Longer sign history improves inventory prediction on the same words

## In plain language

We used the same words and the same two models for
two jobs. One job was to predict which signs appear
in the middle, counting repeats. The other was to
predict their order once those signs were known.
Both models already knew the exact first and last
two signs, the word length, its role in the line and
whether it had been seen in fitting.

The longer-history model improved predictions of
the sign inventory in both transcriptions. That gave
the larger point-estimate gain overall. The model
also improved the order on unfamiliar words in both
transcriptions. Ordering remains uncertain overall
in ZL and on familiar words in both. This shows the
longer model uses more than one kind of information
on the unfamiliar roster. A follow-up will hold the
documented sign groups intact and let only their
order vary. These predictive effects do not identify
a reading or language.

## Frozen result

**OPEN_OR_MIXED.** Longer sign choice at fixed
longer continuation improves ALL and BAG in both
full panels. ORDER is positive in IT and open in
ZL, so the joint full verdict requires information
that this run does not resolve. In the unfamiliar
panel all three gains pass in both, and all three
point estimates stay positive with each physical
group deleted. Both history models use the same
width/slot/role position weights. The design holds
roster membership and those weights fixed, including
the known-spelling partition.

The E2109 full support is identical at 947/2,126
words in 42/45 groups. Unfamiliar support is 791/1,642
in 41/45 groups; familiar 156/484 in 25/36; no free
i/e 343/897 in 39/44. Short widths, invariants and
singletons are counted separately. The fixed cap
censors 7/8 words before stock membership. The
observed ORDER point estimates and counts reproduce
E2109. E2110 adds the complete law and inventory
mass for those same words, without comparing means
across changed observation sets.

| Roster | Gain component | ZL [paired range] | IT [paired range] |
| --- | --- | ---: | ---: |
| FULL | ALL | 0.62267 [0.39667, 0.85822] POSITIVE | 0.99734 [0.78249, 1.22005] POSITIVE |
| FULL | BAG | 0.51334 [0.31617, 0.70386] POSITIVE | 0.73191 [0.55403, 0.91556] POSITIVE |
| FULL | ORDER | 0.10933 [-0.08038, 0.25839] OPEN | 0.26543 [0.13197, 0.40075] POSITIVE |
| UNFAMILIAR | ALL | 0.65309 [0.41689, 0.88965] POSITIVE | 1.08867 [0.84762, 1.35919] POSITIVE |
| UNFAMILIAR | BAG | 0.52189 [0.31485, 0.71494] POSITIVE | 0.80145 [0.60200, 1.02047] POSITIVE |
| UNFAMILIAR | ORDER | 0.13119 [0.02390, 0.23492] POSITIVE | 0.28722 [0.16841, 0.41600] POSITIVE |
| FAMILIAR | ALL | 0.76706 [0.12420, 1.39426] POSITIVE | 0.65481 [0.14814, 1.17566] POSITIVE |
| FAMILIAR | BAG | 0.43104 [0.12556, 0.75675] POSITIVE | 0.31384 [0.03494, 0.61923] POSITIVE |
| FAMILIAR | ORDER | 0.33601 [-0.33626, 0.89607] OPEN | 0.34097 [-0.08031, 0.74479] OPEN |
| WITHOUT_FREE_I_E | ALL | 0.47638 [0.17117, 0.78686] POSITIVE | 0.92049 [0.56216, 1.25540] POSITIVE |
| WITHOUT_FREE_I_E | BAG | 0.38258 [0.15084, 0.61276] POSITIVE | 0.68825 [0.45815, 0.90977] POSITIVE |
| WITHOUT_FREE_I_E | ORDER | 0.09380 [-0.13549, 0.28286] OPEN | 0.23224 [0.01119, 0.43975] POSITIVE |

The fitted-law identity is ALL = BAG + ORDER.
Each component is longer minus shorter, in
equal-group bits per informative word. Assessed
intervals use the same 2,000 paired group draws
rule and .02-bit point and deletion guard. The full
ALL all-deletion limits are [.57891, .66954] and
[.96050, 1.03256] bits. Full BAG limits are
[.47570, .55531] and [.68152, .75961] bits.
The no-free-i/e inventory gain persists in both
views. In the IT familiar panel the inventory gain
meets its guard with a broad interval and is close
in point estimate to ORDER. These estimates do not
compare BAG versus ORDER as a separate paired test.

Development folds and transcription views have
prior exposure and dependence. The improvement
is in a fitted spelling law under supplied controls,
with underlying written units and meaning unresolved.
No certified intermediate breakthrough is claimed.

## Verification and closure

Full positional sums use independent backward and
forward paths. The exact finite known mass is
partitioned separately; narrow unknown mass has a
positive-complement guard. Conditional order
enumeration is unchanged. Verified both source
journals, outcomes, all equal-group summaries,
group-deletion ranges and checksum receipts.
Actual runtime 7.402/6.890 s, 101,458 encoded
bytes, maximum numerical difference 3.979e−13.
Both strict E008 passes close. No native repair,
protected, raw, image or external access. Next
test the intact documented sign-group prediction.

[Protocol](../experiments/E2110_INVENTORY_ORDER_DECOMPOSITION_PROTOCOL.md) |
Closure |
[Preceding order result](E2109_INVENTORY_POSITION_REPORT.md)
