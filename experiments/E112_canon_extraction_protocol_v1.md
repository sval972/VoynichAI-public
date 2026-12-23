# E112 — Lossless primary Canon XML extraction v1

Registered 2026-09-30. Input only E111 primary XML0.4.0; retain older conversion unchanged. Adapt E086 byte-span/event extraction into a new module without modifying sealed code. Capture div,head,p,add,choice,sic,corr,lb,pb,milestone and every decoded body-text event. Retain exact raw span/hash, namespace-aware path, parent, attributes and top-level book path. Nested divisions remain untyped. No tokenization or model reading.

For head,p,add,choice,sic,corr retain inclusive decoded text. Explicitly mark this diagnostic text as unsuitable for model training because choice may include both original and corrected alternatives. Events must retain enclosing add,choice,sic,corr paths. No bracket stripping, whitespace normalization beyond XML parsing semantics, correction selection, line-break repair, old/new alignment or inferred chapter labels.

Use CPU, expected under one minute, under150MiB artifacts; stop on parse/span/coverage failure and preserve diagnostics. Tests: namespace/Unicode, quoted angle in attribute, nested book context, whitespace/tails, XML entities, choice alternatives, literal brackets, CDATA, empty tags and DTD rejection. Independently use ElementTree tree/fragment parsing to compare all captured nodes, raw hashes, inclusive texts and direct-parent character coverage. Shared underlying Expat engine is a limitation.

Success permits a separate reading-policy and grouping protocol, not statistical training. Report exact annotation inventory and remaining policy uncertainty. No native exposure, no Azure/GPU and no new downloads.
