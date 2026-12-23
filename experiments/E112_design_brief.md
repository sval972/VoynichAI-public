# E112 design brief — Lossless Canon XML extraction

Use only the new E111 primary XML0.4.0, separately identified from E085's0.2.0 conversion. Register a lossless structural extraction before creating a reading view. Preserve source byte spans, XML paths, top-level book identity, heads, paragraphs, literal bracket characters, add and choice/sic/corr alternatives, and inline milestones. No decoder, vocabulary model, source split or native text.

Do not concatenate sic and corr into a training reading. An inclusive event ledger may retain both alternatives while explicitly declaring itself unsuitable as model text. Distinguish top-level books from untyped nested divisions. Report coverage and every source-defined editorial element; do not infer meanings for literal brackets from typography alone.

Reuse tested extraction infrastructure where suitable, and independently replay raw fragments and character coverage. Only after this preparation should a separate protocol select a reading policy, freeze meaningful source groups and assess eligibility. The old conversion remains unchanged and no cross-version alignment is implied.
