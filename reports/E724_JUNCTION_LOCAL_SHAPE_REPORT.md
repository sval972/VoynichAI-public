# E724 — A fixed junction-local relation fits unflagged source pairs, with limits

16 October 2026. Exact finite string-relation control, not a decipherment,
learned forward model or certified Sanskrit grammar.

## Plain-language explanation

**Question.** Can the differences between supplied word components and written
strings be confined to small neighborhoods around their junctions and ends?

**Approach.** Fix several precise rules before running. Some permit changes
only near component junctions, others near the outside ends, and others near
both. Compare their minimum changes with an unrestricted edit calculation.
Keep reconstruction-flagged examples separate and check every calculated path.

**Finding.** The rule allowing changes within two codepoints of both kinds of
boundary can reach the unrestricted minimum for all356complete unflagged pairs.
Thirty-two pairs actually change;19of those fits still protect some input
characters. The same rule fails37reconstruction-flagged pairs. Every result,
including the narrower rules' failures, is retained.

**Limits.** This is permission to transform one supplied string into another,
not a model that predicts which transformation to make. On94unflagged inputs,
the broad rule can rewrite every input character, so its fit supplies little
locality evidence. The component strings and their cuts were supplied in
advance. We have not discovered a language, grammar or mapping in Voynich.

**Next step.** Freeze a small source-group prediction test: learn explicit
end-rewrite choices from other source groups and predict the written forms of
the remaining known inputs. Report identity cases, real changes, new input
types and wrong rewrites separately. Do not widen this completed relation grid
or apply it to native text after seeing these fits.

## Fixed relation and oracle inputs

The [registered protocol](../experiments/E724_JUNCTION_LOCAL_SHAPE_PROTOCOL.md)
uses every unchanged E723pair. Direction is supplied concatenated Unsandhied
components to the written outer FORM. Component cuts are known oracle inputs.
Literal Unicode codepoints stay unchanged; they are not assumed to be phonemes
or historical glyphs. Incomplete pairs remain NOT_EVALUABLE.

Matches cost0and substitutions/deletions/insertions cost1. Editable characters
and insertion gaps refer to fixed original-input coordinates. A radius r
around gap k permits character indices[k-r,k+r)and insertion gaps[k-r,k+r],
clipped to the input. Internal cuts and outer ends are distinct supports.
ID permits no edits; UNRESTRICTED is ordinary Levenshtein distance. All models
are mathematical relations, not a complete sandhi rule inventory.

The backward recurrence returns an exact minimum cost, exact number of minimum
operation paths and one deterministic priority witness. Incompatibility is
distinct from the registered250,000cell censor. No natural query was censored.
All four incomplete pairs retain eight NOT_EVALUABLE results each.

## Every predeclared model and complete-pair class

“Global minimum” means reaching the unrestricted minimum, not a historical
ground-truth analysis. “Universal” means all input characters can be replaced
and at least one insertion gap is available, so arbitrary outputs are reachable.
“Protected change” counts nonidentical global-min fits with some input protected.
Ambiguity counts multiple minimum operation paths, not multiple translations.

### Complete unflagged pairs

| Model | Finite | Incompatible | Global minimum | Higher cost | Ambiguous | Universal | Protected change |
|---|---:|---:|---:|---:|---:|---:|---:|
| ID | 324 | 32 | 324 | 0 | 0 | 0 | 0 |
| I1 | 326 | 30 | 326 | 0 | 1 | 0 | 2 |
| I2 | 326 | 30 | 326 | 0 | 1 | 0 | 2 |
| E1 | 350 | 6 | 350 | 0 | 0 | 18 | 25 |
| E2 | 350 | 6 | 350 | 0 | 0 | 94 | 13 |
| B1 | 355 | 1 | 355 | 0 | 3 | 18 | 30 |
| B2 | 356 | 0 | 356 | 0 | 4 | 94 | 19 |
| UNRESTRICTED | 356 | 0 | 356 | 0 | 4 | 356 | 0 |

### Complete reconstruction-key-present pairs

| Model | Finite | Incompatible | Global minimum | Higher cost | Ambiguous | Universal | Protected change |
|---|---:|---:|---:|---:|---:|---:|---:|
| ID | 1111 | 1272 | 1111 | 0 | 0 | 0 | 0 |
| I1 | 1464 | 919 | 1464 | 0 | 162 | 0 | 353 |
| I2 | 1487 | 896 | 1487 | 0 | 184 | 0 | 376 |
| E1 | 1645 | 738 | 1645 | 0 | 1 | 190 | 528 |
| E2 | 1838 | 545 | 1826 | 12 | 158 | 443 | 612 |
| B1 | 2119 | 264 | 2119 | 0 | 227 | 190 | 1002 |
| B2 | 2346 | 37 | 2346 | 0 | 423 | 512 | 1070 |
| UNRESTRICTED | 2383 | 0 | 2383 | 0 | 439 | 2383 | 0 |


HJ2 is supported ON THESE FIXED PAIRS: B2 reaches the global minimum for
all356complete unflagged pairs, without censoring. Its324identity cases do
not supply new positive transformations. Of32changed pairs,19retain protected
input characters;13fall under universal-output support. B1fits355pairs and
protects more changed inputs. These planned views answer different constraint
questions; we do not pick a radius as a proven historical mechanism.

B2is incompatible with37complete flagged pairs. The first five failures in
original source order are retained in the fixed example ledger,
alongside all source strings, masks and model witnesses; the unflagged example
list is empty because there are no primary failures. Flag semantics and all
source-layer uncertainties remain unresolved. No radius3or extra-rule rescue
is performed. Even finite fits can require more edits than unrestricted paths,
as the retained E2flagged results show.

## Scientific verification

Sixteen fixtures cover identity, protected cores, gaps, empty strings, exact
path multiplicities, mask radii, Unicode, censors, invalid coordinates and
protected roles. A separate brute traversal enumerates every allowed operation
path over all binary strings of length up to3and every character/gap mask:
17,550questions. Every minimum and exact path count agrees.

The [independent audit](../results/E724/v1/independent_audit.json) imports no
new alignment module. Its forward diagonal shortest-path calculation replays
the exhaustive questions and all21,944natural pair/model records, including
the32incomplete records. It checks all17,136finite witnesses and144,775operations,
every allowed coordinate/cost, exact path multiplicity, deterministic witness,
global-min comparison, summary and illustrative-example selection.

The [complete result](../results/E724/v1/summary.json) and per-pair ledger retain
source/group/kind pointers and every planned model. This verifies finite
arithmetic and scope, not annotation semantics, original orthography, independent
source truth or a causal phonological interpretation.

## Research decision

Local transformation permissions can describe these source differences without
solving a reading task. Predicting a useful transformation from context is a
distinct requirement. A restrained source-group control should test that gap
before any native adaptation, with all supplied inputs and adaptive TRAIN history
declared. Identity-heavy accuracy must not hide failure on actual changes.

No protected/native text, new source, image, language/key score, prior/model fit,
GPU/Azure, installation, reset, contact or publication occurred. Both guards
closed without physical disk events. Original source versions, incomplete rows,
flagged failures and all earlier model/wordcut grids remain unchanged. This
fixed locality grid is CLOSED; its result establishes no Voynich language,
sounds, meaning, word equivalence or decipherment.
