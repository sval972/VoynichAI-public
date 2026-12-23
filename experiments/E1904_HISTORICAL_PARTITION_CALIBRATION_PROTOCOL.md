_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# E1904 - Calibrate full hidden-space recovery on known historical word division

## Decision packet

E1900 reached much higher joint probabilities of the recorded
Voynich cuts with facing signs than with widths. E1902 transports
that information across matched witness fits. E1903 finds that
identities beyond q and y contribute independently of those two
categories. E1901's complete-word frequency mixture failed.
One explanation is that finding cut locations from neighboring
signs is appreciably easier relative to productive spelling in
the Voynich editions. Another is that existing word divisions in
written text likewise favor short local cues at complete-partition
scale. E1218 scored the direction of sign predictions in a known
abbreviation control. E1860 and E1896–98 deliberately hid a single
space. Neither measured this relative advantage when all spaces
are hidden. Select the direct matched comparison. Defer another
native interpolation and another deliberate single-space challenge
because neither determines the historical calibration.

## Evidence, inputs and permission

Use the three exact derived objects and hashes in the registration
with one producer pass and one independent auditor pass each,
in listed order. E008 supplies only already eligible TRAIN lines
under the E005 development folds, with ZL and IT separate. E013
supplies paired conservative accepted runs in the abbreviated
accepted 59,158 pairs in 11,347 runs across 123 known page events.
Preserve original event identities and inherited exclusions.
Accepted runs can be fragments of physical lines. Literal
codepoints remain edition-specific.

The three exact-hash histories report UNKNOWN. Manual repository
reconciliation checks E008/E013, E1218/E1228, E1860 and E1896–1903.
These are new prospectively registered passes on known eligible
derived evidence. Earlier exact passes and other scopes stay
closed. Do not read original transcriptions other than the
specified derivations, source editions outside those derivations,
images, protected text, other witnesses or cached source bodies.
No retries or backfill.

## Same scoring question and support

Each of four separate fits sees an unsegmented codepoint stream
and the common three-word minimum. Use E1900's candidate graph,
unknown alphabet symbol, learned count continuation and width
prior. EDGE uses the original paired inside/cross-boundary sign
odds fitted on noninitial slots. SPELL uses the same width and count
and the original productive spelling law by role. WIDTH is the
width/count reference. AUG remains a descriptive output, with
the same fixed strength as E1900. Each held physical group or
edition page event is absent from the fit. Both actual counts and
every cut are hidden from the scorer.

The fit and evaluation pools admit 3–20 words and no more than
120 codepoints, requiring both forms of each historical run to
qualify. For cohort admission, a geometry cell is recorded word
count and floor(total codepoints/8). Start with cells having at
least eight lines/runs in at least five physical groups/page events
in all four panels. Before examining any score, keep historical
runs whose two forms lie in these cells. Pick up to six per
historical page by hash of run ID, identical for both forms.
Repeat the joint geometry support screen after the cap. Use all
native lines and selected historical runs in their surviving cells.
Some historical forms may fall into different cells. Freeze cell
weights proportional to the smallest evaluation cohort size
among the four panels. Weight groups equally within each cell.
Both shape variables serve the evaluation design, and the actual
word count is also the log-score denominator.

## Evidence rule

The primary quantity is EDGE minus SPELL in true complete
partition log probability, in bits per recorded word. Form four
primary contrasts of that quantity, each Voynich reading minus
each historical form. Require 150 target lines/runs and 25 physical
groups/page events in each panel after geometry filtering, and
500 paired edge opportunities in every scored fold's training fit.
For each contrast use all single-group deletions and a fixed
2,000-draw exponential-weight bootstrap with seed 1904000.
Use one group weight across both views of a source wherever the
group occurs. Weight the two sources independently. Keep cell
weights fixed for resampling and deletions. Use sorted draws
50 and 1949, zero-indexed, as interval endpoints.

- VOYNICH_STRONGER requires both native EDGE–SPELL points above
  zero and every contrast above .025 bits at the point and all
  deletions, with all interval lower bounds above zero.
- HISTORICAL_STRONGER requires both historical EDGE–SPELL points
  above zero and the symmetric negative four-contrast screen.
- OPEN covers eligible results that miss those joint gates.
  Similar or weak results leave the magnitude difference open.
- UNASSESSABLE records inadequate support with no rescue cohort.

Report the four models' exact recorded-partition recovery and
complete log probability as descriptors, including edge and
spelling improvements over WIDTH. If an advantage appears in
known writing, its presence alone supplies limited discrimination.
Even a consistent margin across all four contrasts concerns this
one edition, tested geometry and these fitted laws. Genre, sign
inventory, editorial policy and native lines versus historical
runs can affect the contrast. It cannot establish physical breaks,
a language, or a historical production mechanism.

Qualify the exact partition dynamic program against exhaustive
alternatives and test geometry refusal, shared weighting and
deletion. Require both full-size invented phases with supported
contrasts before any source pass. Expect under four minutes per
phase on local CPU. Hard limit 300 seconds, 512 MiB working set
and 16 MiB result per pass. Preserve progress by fold and original
failures. Cap storage through the existing bounded serializers.
