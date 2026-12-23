# E1063 — Preserve the deliberately oversized fixture bytes

## Plain-language explanation

The qualified test includes a complete JSON body at the524288-byte limit and
the same body with one additional space beyond that limit. The second must be
refused before parsing; its trailing byte is intentional. Both the original
failed-qualifier fixture and the separate successful v2 fixture are frozen.

Git's whitespace check correctly reports those two owned test files. Trimming
them would change the qualified boundary case. The complete original diagnostics
remain private in their captured artifact; no unfiltered Git hunk was displayed.
A narrowly qualified checker accepts only those two exact paths, line1, frozen
SHA256values, exact524289-byte lengths, complete diagnostic/fixture byte equality
and the expected closing-brace/one-space ending. All other diagnostics refuse.

This is an operational exception, not a scientific result or a broader whitespace
policy. Root Git/LFS attributes and all frozen code/protocol/source boundaries
remain unchanged. No source request has been made at this stage. The substantive
metadata experiment still requires its committed release and completed launch.
No article, native text, image, meaning, language or decipherment follows.
