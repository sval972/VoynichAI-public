# E1180 complete cost qualification — 1 November 2026

## Plain-language account

**Question.** Is the exact count-hidden comparison feasible without truncating
counts or reducing the manuscript sample? **Approach.** Run the full frozen
procedure twice on invented strings with all original TRAIN line lengths,
groups and folds, using the unchanged model parameters. Include every count,
leaf polynomial, class mixture and bootstrap output in the independent audit.

**Finding.** PASS. The producer took 64.010 seconds before its manifest and the
auditor 73.261 seconds. Conservatively adding the 18.067-second producer manifest
interval and one second per receipt gives forecasts of 169.616 and 156.391
seconds. Both are below 750. Projected output, including reserve, is 58,096,778
bytes, below 128 MiB. No retry, reduced sample or count cutoff was needed.
All two new cost-packet passes are consumed and closed.

**Limitations.** Invented-string scores are not manuscript evidence. Actual
spelling can affect runtime and compression; live 900-second and 128 MiB caps
remain. No actual G likelihood or gain was computed in either preparation block.

**Next step.** Activate the frozen native TRAIN study once after a local commit;
one producer and auditor pass per three new derived inputs. Original TRAIN
source and cost scopes remain closed. No protected data or new fit is authorized.

## Records

Cost freeze e127d08f96; six scientific tests passed. Full inputs, results,
coefficient comparisons and original timings in results/E1180/cost. Qualification
and closure in data/metadata/E1180_cost_qualification.json and
E1180_cost_exposure_and_closure.json. Native registration binds three locally
derived inputs to their parent identities and checksums; source-history index
misses are not claims of first use or independence. Actual core allowance after
cost audit: 26% used, 74% remaining, secondary unavailable. Two preparation-only
blocks are complete; native execution follows, not another preparation cycle.
