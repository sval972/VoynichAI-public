# E940 — Prospective predicate precedence clarification

21October2026, after registration but BEFORE implementation/qualification/source.
Original protocol and registration stay unchanged. Resolve the overlap between
"different assessable title =>False" and "any malformed registered DOI/ee =>None":
False applies only to otherwise assessable metadata. No datum has been viewed.

For emptyhits, primaryFalse/NO_TARGET_POINTER. For a nonempty singlehit, reason
precedence is: knownclosedIEEEidentifier =>None; malformedregisteredeeform=>None;
any refusedrecognizedDOIcandidate=>None; >1ASCIIcasefoldDOIgroup=>None;
unassessabletitle=>None; otherwise mismatchedtitle or nocandidate=>False;
otherwise targettitle+allvalidonegroup=>True. Retain all rejection reasons and
all recognized candidates, including later valid candidates after an invalid one.
No firstbad-latergood rescue. Auxiliary omission alone does not change primary.

Closedidentifier detection conservatively compares an IEEEhostname/path against
the known8270154document path, case-insensitively/ignoring optionalterminalslash;
it blocks admission and does not rewrite/follow the sourceURL or authenticate it.
DOIcasefold grouping is a declared identifier-comparison policy retaining every
literal, not a claim of independent records or silently replaced source values.
This clarifies refusal precedence; it supplies no new source result or permission.
