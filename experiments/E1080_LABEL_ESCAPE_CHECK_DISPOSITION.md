# E1080 — Original patterns confirmed; proposed correction rejected

The preceding E1080_LABEL_ESCAPE_CORRECTION.md is a failed proposed diagnosis,
not an authoritative description of the saved specification. Its first owned
assertion failed before either proposed output was created. The original JSON
patterns contain one backslash (code point 92) followed by t (116), which is the
correct regex escape for actual tab whitespace. The human display added a JSON
escape layer; interpreting that display as file bytes caused the false diagnosis.

An independent owned check constructs test inputs with chr(9) and chr(92), checks
the saved pattern code points, accepts actual tabs and rejects literal backslash/t
and bare t for both roles. The original input spec and registration are unchanged.
No execution spec v2 or label_escape_correction.json exists or should be created.
Do not rerun correct_E1080_label_escape_OP.py; preserve its failed guard and code.
Use the original input spec and include this disposition in qualification/freeze.
No new cached label/annotation/pointer parse or image view occurred.
