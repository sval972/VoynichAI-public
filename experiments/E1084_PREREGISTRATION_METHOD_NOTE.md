# E1084 — Exact static HTML retention chosen before registration

The initial decision note proposed a managed find window. Before any E1084
registration, implementation or source call, choose one exact verified-TLS HTML
GET instead. Retaining the page bytes lets the experiment preserve the literal
href attribute, which a managed text window may replace with a navigation handle.
The initial proposal is preserved; no E1084 call or frozen contract failed and
no client fallback is executed. This becomes the sole prospectively registered
transport. The URL, first known index and named entry are unchanged.

The output is a literal URI-reference only. Preserve absolute versus relative
form and every supplied base attribute separately; do not resolve relative
paths, construct a document URL, follow links or retrieve a PDF in this scope.
E1083 remains False with zero followups inside its closed one-query scope.
