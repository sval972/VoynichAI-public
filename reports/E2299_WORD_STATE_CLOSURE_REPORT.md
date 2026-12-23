# Even word-driven dictionary changes must leave many neighboring words in the same state

## Plain-language account

After testing a fixed rotation, we allowed a much freer rule: each written word belongs to one dictionary and can choose whichever dictionary comes next. The only requirement is that the same word always makes the same choice. If several words can directly follow it, those words must therefore belong to the same next dictionary. Following chains of such relationships can force two words to share a dictionary even when they have never been seen together.

On held leaf groups, other groups forced **24.2% of different-word transitions in ZL, 41.0% in IT and 43.5% in FSG** to stay in the same dictionary. Each counted conclusion could be reached independently from three disjoint sets of donor leaf groups. Removing any two donor groups cannot undo it. On the stricter panel using only word identities and ranks shared by all three readings, the fraction was **15.1%**, or 417 of 2,766 transitions.

The rule permits staying in one dictionary, so these results put a ceiling on switching. They neither show that the manuscript uses a state machine nor identify individual dictionary states. When every physical group was allowed its own assignments, the evidence from separate lines was much weaker.

## Held-group results

| Reading | All eligible transitions | Full donor bank forced | Robust across three donor sets | Robust among novel pairs of previously seen words |
|---|---:|---:|---:|---:|
| FSG | 11,419 | 7,336 (64.2%) | 4,970 (43.5%) | 3,302 / 6,027 (54.8%) |
| IT | 10,975 | 6,766 (61.6%) | 4,503 (41.0%) | 3,014 / 5,629 (53.5%) |
| ZL | 4,259 | 2,146 (50.4%) | 1,031 (24.2%) | 692 / 2,054 (33.7%) |
| Shared equal-count ranks | 2,766 | 1,116 (40.3%) | 417 (15.1%) | 267 / 1,157 (23.1%) |

Each full-bank fraction is sharp for the equalities supplied by that bank alone. The disjoint-set figures are conservative lower bounds. The three proofs for one queried pair can differ from those for another. Identical adjacent words were excluded. The novel-pair results survived every single held-group omission above 50% in FSG/IT and above 10% in ZL/consensus. They are conditional on both words occurring in the fitting data.

Within individual physical groups, robust fractions were 6.4% FSG, 6.5% IT, 0.19% ZL and 0.04% consensus. None reached the registered 10% local threshold. Sharing dictionary conventions across leaves is a substantive condition of the stronger result. The separate transcriptions have shared editorial origins.

## Cycle 39 decision and verification

E2297 found no fixed tested rotation that jointly retained word, pair and triple recurrence in the known Latin samples. E2298 gave a direct all-period manuscript contradiction even with private leaf dictionaries and free line starts. E2299 extends the analysis to an arbitrary word-driven update and quantifies required stays when its conventions travel across leaves. These are reproducible constraints on explicit families. They supply no plaintext, semantics or language identification.

Next test the recording assumption behind the E2298 certificates. A small cycle can sometimes be checked by two ordinary lines containing the same two whole words at different spacings. Screen once for a compact two-line case outside all named public-exposure and closed image scopes; a negative preparation parks the physical route. Independently, measure whether allowing one unrecorded or extra boundary per line can reconcile the cyclic constraint. A boundary shift can change several downstream word ranks, which the token-exception count alone does not address.

[Protocol](../experiments/E2299_WORD_STATE_CLOSURE.md), freeze `8b51b894b23249129ecfac890db130ad4f476784`. An independent explicit traversal of the bipartite equality graphs agreed with the union-find implementation on every full bank and disjoint partition. The [summary](../results/E2299/producer_summary.json) SHA256 is `e962c1eb5771f0aa1370dd43c6a4db827d7182d9001692406de0fe801c4219f4`. All four inputs in each phase closed.

## Source coverage clarification

All transitions are between retained words. The source projection omits original line-initial words, so those transitions are outside this result.
