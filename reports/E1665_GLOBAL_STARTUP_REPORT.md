# E1665 — A pooled observed-stock copier can reach the agreed spellings within 45 starts

## In plain language

We asked how many starting forms a simple copier would need before
it could produce all 1,114 agreed target spellings. Earlier tests
gave each group every recorded spelling from other groups. Here
all groups shared one initially empty stock. The copier could add
a recorded form by one edit or by combining the beginning and
ending of two available forms. It could choose a favorable order.

We proved that at least 36 starts are necessary. A separate,
audited construction reached every target with 39 starts. That
fits the comparison budget of 45 starts, one per physical group
in total with free placement. The construction gets to choose
its initial forms after seeing the recorded collection. It is
a reachability result for agreed targets. The next test will
ask whether the same budget works when the copier uses only one
transcription and one sign-counting convention.

## Frozen evidence

GLOBAL_BUDGET_FEASIBLE, exact AUDIT_PASS. Freeze
5933b3703c4c6cb28a69da10557c826e64563395. Exact source checks
reproduce 3,900 types, 17,489 union edit edges and 501 components.
The 1,114 corroborated targets occupy 59 components, across
3,063 positions on 441 identical retained tails. There are 326
sealed singletons overall, 35 with targets, and one selected
sealed pair with a target. The 36 disjoint seals prove the lower
bound. The upper schedule starts with their 36 seeds, then adds
three. It reaches 176 components and all target types. The exact
global minimum lies in [36,39]. Requiring every recorded type
would change the target and is outside this decision.

A splice uses one representation at a time. Reached forms can
then be available in the union of separate representations. The
construction uses arbitrary order, observed intermediate types
and target-aware seed selection. There is no historical order,
copy probability, language or semantic interpretation.

Complete artifacts are byte-identical, SHA256
14d9127c6c284f71e019a396ffa289f62b5e8703058584c1a52b77e6d0d97960.
Producer 2.49 s, auditor 12.52 s, under 123 MB. Two exact E008
derived TRAIN passes closed. Two initial invented-only failures
are retained. One fixture expected an extra sealed pair despite
an outside recipe. A later output expression treated a component
list as a set. Both were corrected before the native freeze and
full-size owned verification. No raw, protected, images, outside
access, earlier result payload or retry.
