# E731 — No qualifying changed complete block for the proposed control

16 October 2026. COMPLETE; fixed readiness scope CLOSED. R1 passes; R2 fails.
The proposed whole-block rule-compatibility experiment is **NOT_READY and was
not run**. No reconstruction/normalization/partial-block rescue was attempted.

## Plain-language explanation

**Question.** Do our existing Sanskrit examples contain a complete passage
that is reliable enough, under the declared checks, to test actual joining
changes with the newly checked rule inventory?

**Approach.** We kept all previously admitted TRAIN blocks. A passage had to
contain only complete, unflagged supplied word forms, agree across its recorded
text layers, and be convertible using the fixed spelling policy. We converted
word pieces separately so their boundaries could not accidentally create a
different sound. The original text remained unchanged.

**Finding.** Of 534 blocks, 29 passed these checks, but every one had identical
input and output sound streams. Four other blocks failed the spelling
conversion, and 501 contained at least one token that was incomplete or
flagged. There is no qualifying changed complete block for this particular test.

**Significance.** Testing only the 29 unchanged passages could give a misleading
impression that the rules work: simply copying the input would also succeed.
The readiness gate prevents that weak test from being presented as progress
on difficult word changes.

**Limits.** This does not show that the flagged material is wrong, or that
Sanskrit or an Indic connection to Voynich is unlikely. We do not yet know
exactly what the reconstruction flag guarantees. The conservative spelling
policy can also reject legitimate forms. Those are separate questions to
investigate, not grounds for silently weakening this completed test.

**Next step.** Investigate primary documentation for the reconstruction flag
and provenance of supplied word forms. Keep the fixed rule inventory available;
register a different control only when its source assumptions are explicit.

## Population, fixed gate and results

Input was only E723's previously exposed external TRAIN projection: 2743
outer-token records grouped into all 534 accepted source blocks. E723's refused
or empty source-file dispositions remain unchanged. No protected corpus,
global dictionary, new source or native text was opened.

The ordered checks were fixed before new counts: whole-block complete/unflagged
status; exact source-layer agreement; nonempty component/parent strings;
literal input conversion; literal parent conversion. Input word pieces and
observed parent forms were each converted separately with frozen E730. The
unit streams were then concatenated across those explicit boundaries, without
normalizing or removing characters inside a source string.

| Disposition | Blocks | Parent tokens |
|---|---:|---:|
| At least one token not complete and unflagged | 501 | 2543 |
| Input not convertible under fixed policy | 4 | 37 |
| Ready, identical input/output unit streams | 29 | 163 |
| Ready, changed unit streams | 0 | 0 |
| Total | 534 | 2743 |

No block reached another rejection disposition. The 29 ready identity blocks
come from two declared source groups; this does not establish two independent
authors or statistical replications. The four conversion-failure blocks retain
every failed pair ID, literal spelling, unsupported offset and diagnostic spans.
They were not repaired or partially admitted. No compatibility outcome was
computed on the ready or excluded material.

R1 required complete conservation of the prior record/block population and
passes. R2 required at least one READY_CHANGED block and fails. The declared
response is NOT_READY for the proposed next compatibility experiment, rather
than changing eligibility after seeing the result. The scope is closed.

## Scientific checks and interpretation

All 21 correctness fixtures pass, including rejection of an entire block from
one flagged token, gate precedence, unknown input/target, empty data, exact and
changed streams, separate component/parent boundaries, no normalization,
and role/index/ID/group/source errors.

The independent audit regroups every input record, recomputes every gate and
successful stream, and checks literal alias/SLP1 values directly against their
source-table lines. It imports neither the producer block helper nor the
producer lexer. All source coordinates, conversion records, dispositions and
population counts agree. Both guards reported no disk events; qualification
CPU time was about 0.160 seconds, excluding guard startup.

**Supplied information:** component word forms, boundaries and source QA
annotations are oracles for this control. QA availability is partly derived
from the written layer. Absence of a reconstruction flag is an eligibility
label here, not proof of original orthography, historical pronunciation or
independent human verification. The converter is a documented project policy,
not the entire upstream transliterator. These limits prevent transfer of the
readiness result into a language, cipher-family or Voynich conclusion.

E730's source-derived components remain qualified within their own scope;
E727's restricted relation is unchanged. No prediction or decipherment claim
was made. No long run, install, GPU, Azure resource, publication or reset.
