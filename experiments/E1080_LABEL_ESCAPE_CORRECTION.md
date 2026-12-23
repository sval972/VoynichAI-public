# E1080 — Pre-implementation label escape correction

The written protocol requires actual tab whitespace and refuses literal
backslash/t. The original input specification and registration script instead
encode two backslashes in the regex character class. Python interprets that as
literal backslash or letter t. An earlier continuation summary incorrectly said
the saved patterns had passed actual-tab checks; no persisted qualification
supports that statement. This correction supersedes that summary assertion.

Preserve both original registration artifacts unchanged. Before selector code or
actual cached label/annotation/pointer inspection, create an additive execution
specification v2 replacing exactly those two pattern strings with the protocol's
single regex escape. Fix neither target, source, cap, profile nor outcome rule.
The qualification must demonstrate actual-tab acceptance and literal-backslash/t
rejection for both targets, including a hand-specified whole-ledger oracle.

This is an owned implementation defect, not a source-result failure or original
delivery partial. There has been no E1080 source parse, pointer view or image.
