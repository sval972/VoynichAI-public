# E1248 — Exact q allocation at fixed line and spelling margins

4 November 2026. Cycle 35 block 4. One producer and one auditor pass
per exact E1165 EVA TRAIN frame. Both source-history queries miss the
bounded index. E1182, E1240 and E1245 identify both reused frames and
the unchanged grouped-alphabet exclusions. No raw transcription,
historical source, image, STA, protected corpus or old outcome opened.
Reuse E1240's independently segmented source adapter and split guard.

For every admitted noninitial word, strip exactly one leading q.
Keep the empty-base disposition outside the allocation. Keep the
actual preceding y ending, without crossing line boundaries. Assign
second, interior and terminal roles, with terminal taking precedence.
Use a separate graph per page. Each eligible slot is one edge between
its line and its exact stripped-base/role cell. Parallel edges remain
distinct. Preserve every slot identity and exclusion.

**LINE_AND_FORM** posits independent q labels with arbitrary additive
log odds for each line and each page/base/role cell. Conditioning on
both observed margins gives a uniform law over binary assignments.
**LOCAL_SWITCH** multiplies the odds by two after y. **LOCAL_AVOID**
multiplies them by one half. With the same margins the laws tilt
the uniform assignment counts by two or one half raised to the
number of q labels after y. All three are normalized. This tests the
conditional decoration law, with words, line layout and observed
q margins supplied.

Iteratively remove forced vertices with zero or full residual degree.
The remaining graph splits into independent components. Admit a
component only when both side-specific products of binomial choice
counts are at most 50,000. This selection uses only the conditioned
margins and graph. The producer counts score polynomials by line
choices. The auditor traverses vertices on the spelling-cell side.
Convolve exact integer score counts over admitted components.
Fixed, constant-score and over-cap components are retained separately.

Require at least 12 score-variable components and six physical groups
in each view. Otherwise report UNASSESSABLE_MARGIN_SUPPORT and no
aggregate effect. If support passes, compute inclusive directional
tails and Holm-adjust four tests. A direction needs the corresponding
adjusted tail at most .05 and its likelihood strictly above both
alternatives in each view. Otherwise UNRESOLVED. This is adaptive
TRAIN evidence about a conditional law. It does not distinguish a
local causal switch from every omitted within-line property.

Qualify with exhaustive invented allocations, fixed and parallel-edge
cases, known alternatives, selection by margins, and an actual script
fixture entry that checks JSON producer/auditor round-trip equality.
Forecast under 45 seconds and 16 MiB per phase. Caps are 300 seconds
and 16 MiB per output. Preserve partials, retire unused passes on
failure, and keep all exact earlier grids and exposure closures.
