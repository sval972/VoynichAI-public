# E798 pre-data operational details

Both fixed catalogue slots are executed unless a shared stop intervenes. Metadata
selection requires BOTH catalogue schema gates to pass, including valid empty
lists; ordinary failure of the first still leaves the second request available.
Preserve rows from any valid slot but do not execute metadata from a partial pair.
Source IDs `.` and `..` are rejected as URI dot-segments in addition to the
registered ASCII regex; no source value is normalized. Bare volume comparisons
strip whitespace and casefold internally only; `02` is not silently volume2.
Named volume hints recognize the registered Tomus/Volume/Vol labels and decimal
or Roman-letter tokens. Their raw fields/strings and explicit conflicting tokens
remain available; lexical hints are not edition verification or page locators.
