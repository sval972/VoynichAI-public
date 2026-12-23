# E068 design - Ablate the special previous-ending prefix branch

## Plain-language explanation

The special prefix rule usually fails before an output word is produced. But even a failed attempt can change what happens next. Run the same program with just this one branch removed, then measure the entire resulting text. This asks whether the branch materially changes the generator's neighboring-word pattern; it does not estimate what a medieval author did.

## Prospective design

Preserve E026 source/config/seeds19/55 and E067 observation instrumentation. Two variants only: original BASE and NO_SPECIAL. In NO_SPECIAL, the j0/previous-dy/draw<90 special q branch falls through to the ordinary prefix-selection ladder using the same already-drawn random value. No new RNG call, probability tuning, forced successful prefix or language/corpus change. Prove source diff is the single branch guard plus identical observation lines. Include baseline exact replay and repeated ablated seed19 deterministic output. Preserve code, license, all traces and failures.

Measure both mechanism and registered broad structure. Adapt lineage parser only prospectively to distinguish the counterfactual trigger condition from actually taking the special branch; ordinary q proposals can still occur under the ablation. Verify event/output consistency and log when altered trajectories first diverge. Do not assume synchronized random streams after that point, pair individual later words, or interpret a two-seed change as an average treatment effect.

Reuse E027 matched-window metrics (word length, vocabulary diversity, unigram/conditional entropy and neighboring-edge MI/reference) with the same budgets, deterministic sampling recipe, mappings and right-edge references. Retain all representation/budget outcomes and compare against sealed baseline/native results. No new native text is needed. Add only a narrowly preregistered within-line previous-dy -> next-q summary, clearly distinguishing surface spelling from the generator's token-level endsWithDyToken predicate. Preserve whole-text sizes and eligibility; no selecting a favorable window or unitization.

State contrasting predictions before execution: if the branch materially supplies neighboring-edge dependence, removing it should reduce the registered reference-relative signal; if the weak original signal mainly reflects other mechanisms, this specific ablation may have little or inconsistent impact. Either result is specific to this rule/program/seeds, not a verdict on all copying processes. Local CPU minutes, output bounded; no GPU/Azure.
