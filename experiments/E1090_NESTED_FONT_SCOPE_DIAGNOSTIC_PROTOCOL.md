# E1090 — Owned nested-form font coverage diagnostic

23 October 2026 UTC. Register before fixture-generator or analysis code and
execution. This is a source-free test of a newly noticed measurement question,
not a page-reading, retrieval or decipherment experiment. E1089's first release
and launch gate completed, but its source font/render/view stages have NOT run.
Hold them pending this diagnostic; preserve its protocol, frozen code, successful
owned qualifications, raw source and launch record unchanged.

## Plain-language question and prediction

A PDF can put text inside a reusable graphic object rather than directly in a
page's font dictionary. Does the current pypdf inventory overlook a font declared
inside such an object while the MuPDF inventory reports it? If so, the successful
existing fixtures did not establish independently complete font coverage.

Forecast TRUE for the coverage-gap diagnostic, conditional on complete technical
results: a two-page owned PDF whose second page contains a Form XObject with one
nonstandard, unembedded font yields pypdf page-font count zero/supported True,
while MuPDF reports that nested font as unsupported. This would identify a
software-scope gap, not establish any flaw in the real source or its glyphs.

## Fixed owned fixtures and method

Generate three NEW minimal, expressly synthetic PDFs entirely inside
results/E1090/v1/owned/: two pages each, 100-by-100 point default viewport,
unencrypted, no external files/actions/URLs. Only page2 contains owned dummy text.
The control declares standard Helvetica directly in page2 resources. The other
two use one Form XObject under page2's XObject resource dictionary, with the font
declared ONLY in that form's own resources: one standard Helvetica, one invented
E1090UnembeddedFont/TrueType with NO font descriptor or embedded program.
Preserve complete bytes, SHA256, explicit object/resource oracles and separate
unmodified reader inventories. No raster/image/text-extraction/font-program API.

Freeze the generator/driver/checker and exact unchanged E1089 font A/B, input
spec and code-freeze identities before executing. Use fresh bundled processes
for A and B, each checking the full E1089 frozen binding map and its OWN unchanged
E1087 bundled runtime capsule. Use the ordinary controller capsule separately.
Qualify plain-Python typed diagnostic predicates with hand cases first; reject
bool-as-int/count/label/outcome promotions and preserve complete-ledger links.
The generator's construction and a separate literal object/resource checker
verify these owned fixtures. Shared pypdf construction is disclosed; independent
physical or external semantic review is NOT claimed.

Positive primary requires both complete control records to find exactly one
supported page-level font, both synthetic nested fixtures to match their fixed
resource object oracles, and the unsupported nested fixture to show the exact
predicted coverage gap. False only when the complete technical conditions and
owned oracles hold but that prediction does not. None on any required technical
failure, unknown or contract refusal. Preserve actor commands/PIDs/terminals,
whole private inventories and uncertainty. Check full results mechanically,
then receive one compact complete metadata report once; no source pixels.

## Boundaries and consequence

No E1089 source callbacks, font metadata, raster, view_image, pixels or prose.
No actual source-font repair after observations, no source PDF edits, new GETs,
native data, holdouts, model/role changes, contacts, push, cloud or usage reset.
E1088 False and E1086 original identity partial stay unchanged. A positive gap
requires an explicit prospective amendment/new qualified release before E1089
source use; it does not retroactively invalidate the cases already passed or
allow silently editing frozen v1 code/results. A negative result does not prove
all possible PDF resource graphs are covered. Do not tune these three fixtures
or expand to arbitrary graphics/parser fuzzing after their outcomes.

Expected under two minutes local CPU, at most 4 MiB new artifacts, fresh actors
30 seconds each with tree cleanup, no installation/GPU/Azure. All artifacts and
TEMP/cache stay in the repository. Report the question, approach, findings,
limitations and next step in plain language; update state and commit locally.
This source-free diagnostic does not add an original source-stage partial merely
because an owned fixture fails. Scientific value takes priority over quota use.
