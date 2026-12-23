_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._


## Plain-language explanation

**Question.** Do the two core parsers mean the same thing by a line for every
possible ASCII control character?

Preserve the qualified core files and their finite-case evidence unchanged.

**Finding.** A's text splitlines recognizes some additional ASCII control
characters as separators; B's byte scanner recognizes LF. The original owned
admits only printable ASCII, TAB and LF, with the existing exact field/terminal
LF requirements. Other bytes cause an unsupported-input refusal; none is removed,
rewritten, recoded or silently treated as a new delimiter.

**Limits.** This is a prospective support boundary and apparatus clarification,
not a finding about the saved actual traces, Java execution or manuscript text.
The two programs share this small boundary check. The original core10200finite
cases and25refusals are preserved and are not promoted to a universal framing
proof. No actual trace values have been inspected to choose the boundary.

entries on an invented unsupported-control trace. Freeze those checks with the
rest of the process qualification before actual data. An unsupported actual
trace would remain None; no alternate parser, normalization or retry is planned.
The registered first-prefix question and forecast remain unchanged.

The complete paired actual analysis/audit uses guard tag `OP_E1102_final_v1`.
This names the actual computation's final audit, satisfying the existing normal
checkpoint interface. Its completed outer guard must be checked after return;
the audit's own positive fields alone cannot establish that the process ended.
