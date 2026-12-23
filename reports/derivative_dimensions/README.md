_Edited archive copy. Some lines were omitted. See [edition notes](../../EDITION.md)._

# Archived dimensions · curator's decision

**Keep the archive's explicit links. The recorded sizes alone cannot certify the requested field.** All 79 listed heights join correctly in the permitted metadata. Each repeated request has one consistent height. This audit found no contradictory duplicate or missing link. It does not authenticate image contents.

* [A–D · Integer grid](GRID.md). No one convention fits all. At best 55/79 files and 39/56 distinct rectangles match. The project's original one-row limit flags 15 files. The floor-or-ceiling check excludes 16.
* [E–F · Two-axis rounding](SCALE.md). Even allowing continuous width to round to 360, three distinct rectangles cannot be explained by any one of the four rounding conventions applied to both axes.
* [G–I · Field, spacing and landmarks](FIELD.md). Without final enlargement, 70/79 sizes admit multiple local fields under the explicit edge models. No model in the grid applies throughout. Conditional sample displacements are mathematical sensitivities only.
* [J–K · Loss of links](LINKS.md). Even with all four rectangle fields on both lists, losing the unique link would leave 30 entries ambiguous by identity. No such loss was observed.


## Checks

[Original plan](PLAN.md), [restricted projection](ADDENDUM.md), [later exposed checks](EXTENSIONS.md). Offline commands from the project root verify the saved summaries against three digest-checked metadata sources only. Replace `check` by `test` for inventions alone.

```
python -I -B -S tools/check_archived_dimensions.py check
python -I -B -S tools/archive_scale.py check
python -I -B -S tools/archive_fields.py check
python -I -B -S tools/archive_links.py check
```
