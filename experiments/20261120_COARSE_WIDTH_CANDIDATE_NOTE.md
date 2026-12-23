_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Candidate for planning word lengths with record size and word count supplied


## Plain-language account

The stronger H_FRESH generator receives every actual word length and still produces too few close spelling relatives. Earlier generators that predicted word lengths came closer to those relationships, while producing incorrect word counts and unfamiliar-word rates. A remaining question is whether the individual length scaffold contributes to that tradeoff.

One possible comparison would give every model a record's total character size and word count, then make it choose the individual word lengths. All models would use the same frozen H_FRESH spelling law. The rivals would differ in how they plan lengths using the fitted spelling probabilities and the preceding page text. This controls the word-count error exactly and allows individual lengths to vary.

The result could distinguish these width-planning rules through complete-record prediction and generated spelling relationships. A positive score with inadequate generation would retain that limitation. An unresolved comparison or joint failure would park these exact rules. Typed units, word boundaries, related readings and adaptive TRAIN remain uncertain. This supplies no language or translation claim.

E2216 found that EOS-driven lengths lost complete-record forecasts to separate length rules. Its generation came closer to relatives under incorrect counts. E2223's global vocabulary correction retained relationship passes while counts and unfamiliarity still failed. E2217 supplied all widths before vocabulary repair and retained unfamiliarity/relative deficits. E2228's later class/return calibration improves three of four fixed-width checks, with the near-relative shortage remaining. These answers and closed scopes govern selection. E1476 also showed that stopping-rate recalibration explained most of an earlier apparent preceding-sign gain.

The specific new premise would be a common stronger spelling law, exact supplied count and total extent, and a width comparison invariant to ordinary stopping-rate changes. It would use no new rate, strength or dictionary grid. Relevant count-conditioned and length-control registry entries still require a focused check before selection. The elementary conditioning method carries no novelty claim.

Let a retained record have N literal codepoints including its K-1 internal spaces. Its letter budget is L=N-(K-1). Given a positive width profile z(w), define

`A(0,0)=1`

`A(k,l)=sum_w z(w)*A(k-1,l-w)`

and choose the next width with probability

`z(w)*A(k-1,l-w)/A(k,l)`.

All widths are positive. The last word has the remaining letter budget. The same planner is applied by every rival.

| Rival | Proposed width profile before each word |
| --- | --- |
| Uniform compositions | A constant profile, equivalent to any geometric profile under the supplied K and L |
| Fitting spelling rows | EOS width masses under the fixed fitting rows at the same current boundary context |
| Page-updated spelling rows | EOS width masses under the current page-updated rows at that same context |

The two spelling-row rivals share the current pre-word context. This avoids assigning a context advantage to the adaptive rival. Both plan using a profile frozen for the current decision, then recalculate after the emitted word. Their planner is a specified sequential conditional law. A full Bayes conditioning of an unconstrained adaptive generator would require a different partition over future spelling histories.

Multiplying a profile by `c*r**w` multiplies every complete composition weight by `c**k*r**l`. That common factor cancels exactly from the next-width probabilities. The invariance holds separately at every reached history. Thus an ordinary geometric stopping-rate change alone cannot produce a difference after these count/extent controls. Differences concern the non-geometric shape of the width profile. Finite exact-rational and extreme log-domain checks would need to exercise this property.

The complete word density would multiply the normalized width probability by the existing normalized conditional-width H_FRESH density. All models would observe the same available past, update their own generated histories, preserve the 512-address convention, and retain the original fitting priors, stocks, class offsets and return intercepts. The primary comparison should isolate page updating against fitting rows, with the uniform composition law as a compact reference. Proper complete-record scores would use the same K/N budget. Original supplied-width scores would supply contextual integrity evidence.

Generation would retain the established unfamiliarity, exact-repeat, relative and adjacent-record checks, with word count and extent declared supplied. Width opportunities must be included from the start. Same-width pair opportunities and the qualified class/width accounting are available controls for distinguishing a spelling improvement from a changed opportunity mixture. Their formal decision role must be settled prospectively during feasibility.

Available pure code includes endogenous_width_words.length_logs, FactoredWordRows/CounterWordRows, the original return-hurdle partitions, the exact FreshHurdleKernel sampler optimization and the established moments/inference helpers. A stable conditional-width convolution and its independent check are the finite missing implementation. The candidate needs complete normalization, geometric/affine invariance, planted rival and absent-family controls, role isolation, final writer/auditor qualification and a representative CPU estimate. Planning is roughly half an hour to two hours per phase and under100MB of new output, with actual feasibility to be measured on invented data. At most two preparation blocks would lead to EXECUTE/PARK if selected.

Potential inputs would be a verified derived TRAIN result with original frames and reference moments, plus the exact frozen E2228 model definition containing the return fits. Literal checksum history, relevant completed entries and closures must be reconciled before registration. Current corpus admissions for this candidate are zero. Existing images, protected data, historical generator scopes and every old native entrypoint remain closed.

The other two candidate questions currently under consideration concern the same vocabulary-state method on the existing readable historical control, and a physical count of spaces on a reliably located disputed row. Their methodological and localization limitations must enter the same packet. Selection waits for E2232 verification and interpretation.
