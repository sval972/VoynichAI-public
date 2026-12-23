# E994 — Corrected stage filename mapping before any document build

Original OP_E994_stage_preparation_v1 failed while validating its proposed
mapping. It named freeze_E994_OP.py and qualify_E994_OP.py, whereas unchanged
OP007requires freeze_E994.py and qualify_E994.py. No manifest/preparation JSON,
freeze, releasepermit, paper, builder or audit was created by that attempt.

Retain the original preparer/log/failedguard and the unused proposed entry files.
Separate preparationv2 uses the required names, with the same scientific/source/
documentation contract. The new freeze entry records preparationv2 as producer;
the live closer's pre-freeze guard reference is updated accordingly. Original
failed preparer is not reexecuted. Shared planned manifest/preparation paths
were absent at failure and will be produced only by v2. No empirical experiment
or original source pipeline was run or backfilled by either preparation step.
