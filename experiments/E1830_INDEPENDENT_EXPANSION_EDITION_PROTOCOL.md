# E1830 — One independent expansion-edition intake

## Decision

1. Select a fixed public catalogue target for a second
   documented expansion edition. E1826's four disjoint
   triples are too few to calibrate variant identity in
   E013. A distinct follow-up would ask whether visible
   neighbor context helps distinguish **multiple documented
   expansions of the same visible spelling** on excluded
   pages. This is an inversion and abstention decision,
   with a frequency-only rival. It does not reuse E1826's
   true-variant versus near-spelling selector. The
   previously used edition and E267–73 calibration are
   informative but do not answer transport to another
   independent edition.
2. Park positional-map variants. E1829 has support and
   gives no calibrated joint forecast winner.
3. Defer protected and physical intake. No new manuscript
   target or authority is supplied by this study.

## First block and exact source

The only candidate is the Menota catalogue entry for
the target shelfmark GKS 1005 fol. Verify its actual
identity from the return. Its possible suitability is
unknown. Select the shelfmark before inspecting its
annotation or statistics. E012 used the institution's
published anonymous catalogue API for AM 242 fol. It
did not query this target. The literal E1830 history
lookup returns UNKNOWN. Manual review of E012, E013,
E014, E1251, E1265, E1602, E1792 and E1826 finds no
identified use of this exact target. The bounded index
and search do not establish first use or independence.

One direct HTTPS GET to the exact URL below, with a
25-second socket timeout, 60-second elapsed cap and
1 MiB content cap. No redirects, retry, login, catalogue
browse, sibling, raw manuscript or protected source.
Retain the body or partial with SHA256, status and
headers. Inspect only the JSON catalogue descriptors.
Require one explicitly returned matching document ID,
preserve title, version and rights when supplied, and
carry uncertainty if absent. A 4xx/5xx, truncation,
network failure, missing or ambiguous ID parks this
intake. No alternate route after a request starts.

<https://clarino.uib.no/korpuskel-api/rest?command=list-catalogue-documents&session-id=null&no-login=true&corpus=menota&start=0&end=9&sort-key=documentId&sort-reversed=false&filter=&doc-filter=1005>

## Conditional second block

Only if the catalogue gate passes, record the exact
new download URL using the returned ID in E012's
documented endpoint. Run its literal history check
and register that new URL before one direct public
body request. Maximum 24 MiB, 25-second timeout,
60-second cap. Bind the precise edition and rights
before any comparison. Do not replace earlier sources
or fetch unregistered definitions. If the response
has another identified source or format, preserve it
as a refusal and park.

Use an existing validated parser where applicable.
Check for explicit aligned facsimile/expanded spans,
source page and contiguous-context anchors, and
manageable candidate support. Continue only with at
least 20 ambiguous visible forms with multiple documented
expansions and at least 300 eligible held examples across
20 page events under fixed page splits. These are support
criteria before a new held comparison. No parameter
fitting or manuscript inference is authorized by intake.
After two preparation blocks, either freeze and execute
that comparative study or park the source. No third
retrieval, new format, larger cap or source substitution.

If ready, score context versus a frequency-only
expansion law on the same candidates, with unseen
expansions and abstentions explicit. A context advantage
would establish capability on that edition only. Poor
scoring or refusal would retain expansion ambiguity.
Neither outcome translates Voynich or opens holdouts.
