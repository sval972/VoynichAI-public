# E1079 — Preregistration label clarification before implementation

The original preregistration's descriptive primary_gate string contains
`WHOLE_ADDM10037_LABEL_MARKER`. That is a label typo. The original protocol and
input spec explicitly define the Add MS10037root-label marker, number10037,
strict final ASCIIalphanumeric boundary and exactrootID conjunction. Those are
the prospective operative requirements. The descriptive string is not an
executable predicate. Preserve original preregistration/script/protocol bytes;
do not silently rewrite them. This clarification precedes analysis code/GET
and changes no source, prediction, profile, cap, boundary or result.
