# Pre-data field-index interpretation

Strict JSON can represent escaped lone surrogates although that decoded scalar
cannot be encoded as UTF8. Preserve such raw JSON escapes and strings. The index
reports UTF8_bytes null and representability false; no replacement or ignored
bytes. Character length remains the decoded Python string length. Literal
casefold phrase counts refer to the transformed string, not raw byte positions.
They are catalogue wording, not word-boundary semantics or witness identity.
