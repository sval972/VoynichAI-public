# E877 post-seal log preservation addendum

## Plain-language explanation

The E877 final scientific audit and report are unchanged. Its closure seal
selected the still-open closure log, which then received the final printed
summary. The first staging preparation correctly refused the changed log before
staging or committing. This is an operational sealing error, not another
experiment, a rerun, or a new scientific P0partial.

All other original seal hashes freshly agree. The unique 0-byte prefix of
the completed 64-byte log has exactly the original recorded hash; the only
append is the closure's final JSON summary. A separate prefix snapshot preserves
those original sealed bytes. The old manifest is preserved byte-for-byte.
The additive report_artifact_manifest_v2.json binds the completed log/guard,
all originally sealed artifacts and this explanation; it does not claim that
the old full-log binding still matches. Future closures must avoid selecting
their own live log (use an OP-prefixed closure guard or explicitly exclude it).

Next: commit the corrected preservation set and continue the registered
runtime-failure diagnosis. E877 remains NOT_READY, 14 original P0partials,
no weights/model/images/native/holdouts/decipherment.
