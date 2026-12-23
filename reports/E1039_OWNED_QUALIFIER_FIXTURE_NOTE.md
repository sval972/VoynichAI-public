# E1039 — Owned qualification fixture correction

**Question.** Why did the first qualification stop before release?

**Approach.** Preserve the failed qualifier, log, guard, owned input root and
missing normal qualification-result file. Reconstruct only the known owned
fixture, and compare both parsers on its malformed and corrected forms.

**Findings.** A fixture intended to test a non-breaking-space character label
accidentally deleted the ASCII separator after WORD. Both parsers reject that
malformed header. Restoring that separator gives eight supported owned records
under both parsers. Qualifierv2 changes this fixture and version/output paths;
the original parsers, scientific protocol and forecasts remain unchanged.

**Limitations.** No actual TRAIN source was decoded, no source result exists,
and this owned test says nothing about the manuscript. This is not an original
source-stage P0partial or a repaired missing original. The failed qualifier and
its absent normal result are preserved; no placeholder/backfill was created.

**Next step.** Run the separate qualifierv2root before any freeze, launch or
actual training parse. Its successful result is required by the new active
freeze entry point. No source/cap/encoding/parser/cohort/role rescue or language/
key/decipherment claim follows.
