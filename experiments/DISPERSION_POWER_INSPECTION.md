_Edited archive copy. Some lines were omitted. See [edition notes](../EDITION.md)._

# Two-direction power on historical margins | 19 December 2026


## Scope and provenance


| Origin | Path | Size | Blob ID |
|---|---|---:|---|
| 4205e51713 | data/metadata/folio_split.json | 14777 | 72d7967b47d3924bed7f1a48cb98d5ea25362931 |
| 862cf9be53 | results/E1109/v1/summary.json | 500579 | b8770614bba299721af97e763d01fa9bd40cc44a |


Route the four expected configuration names in writer order. Skip both STA payloads. Permit only `configurations[i].by_group[g].distribution` with keys offset (integer), weights (positive decimal integer strings) and denominator (positive decimal integer string). Validate ephemeral keys against split TRAIN only, then discard them without joining group measurements. No distribution at configuration level. Internally supply published overall overlaps **728 ZL and 1,600 IT** from the [TRAIN report](../reports/E1109_Q_PREFIX_REPORT.md), including deterministic strata. Subtract all forced group offsets. Never use the invented totals here. The common-law statistic and all decisions remain unchanged by shifts and positive per-group rescaling.

## Controls and sensitivity of this access

Require 47/28/26 split sizes and 43/45 occupied groups with 16/26 nonsingleton supports. Check positive contiguous integer coefficients, sum equals denominator and log concavity (hypergeometric coefficient ratios decrease, and convolution preserves log concavity for nonnegative sequences without internal zeros). Independently recheck total mass and first moment after dividing each row by its gcd. Check K in support, expected totals 685.159295 and 1467.221130 within half a last place. All subsequent decisions use exact integers and fractions.

For n slots the width of a stratum support is at most floor(n/2) and at least one for a variable stratum. Check total widths between 94 and 210 or between 273 and 799. The rounded largest variable shares 22.62% of 420 and 15.08% of 1,598 allow at most 95 and 241 slots, hence at most 48 and 121 coefficients per group. Each stratum denominator is at most 2^(n−1) by Pascal's identity. The products before reduction therefore fit 2^(5000−3932) and 2^(12676−8787). After reduction, deterministic factors cancel, giving ceilings 2^(420−94) and 2^(1598−273). Counts and sizes here are checks against published constants, not new reads. They cannot revalidate token identity, the underlying margins or wrong-but-plausible shared writer errors.

**Exposure matters.** Published totals, signs (14 positive and zero negative variable groups in ZL, 22 positive and four negative in IT), group concentration, prior conditional comparisons and the new phrase conclusion are already known. This diagnostic was chosen after those results. The conditioning total is itself observed. Even a successful calculation could establish only retrospective sensitivity to specified alternatives. Tiny groups may disclose original constraints through their weights or a forced overlap. The process must never display or retain them, or combine them with published signs or sparse observations.

The framer uses structural names and byte spans, skipping opaque siblings without decoding their values. It trusts pinned writer syntax outside selected paths. Git and Python necessarily process mixed bytes privately. Reject this plan if policy forbids even that handling or if memory, tracing, diagnostics or timing observation would defeat the intended isolation. No claim of protection against a malicious runtime, privileged observer or compromised machine. Keep normal safeguards active.

## Output and operational limits

Per reading only, `size_common`, `size_wide`, `power_against_common` (reject wide when common holds), `power_against_wide` (reject common when wide holds), `moderate_reject_common`, `moderate_reject_wide` and `feasible` for both exact powers ≥ 4/5. Decimal probabilities to nine places may round near-certainty to one. The flag uses unrounded ratios. No observed statistic, rank, group, cutoff, margin or realized rejection. Failure of the benchmark on either reading leaves the planned comparison unsupported. A pass confers no scoring permission.

Require separate written approval for these exact pins, reputable owner runtime, clean unchanged checkout, no other writer, monitoring, profiling, redirection, alternate object store, Git maintenance, locks or cache. Check all nine script hashes before import, Python 3.13.15 x64 and 1,899-file runtime inventory, repository configuration and full owner status with untracked files (up to 120 seconds for status alone). Require both origin and current 100644 trees, lengths, reachable commits, stable historical sources and split, no side configuration, unchanged holds and budget, at least 10 MiB free and unused `tmp/both-power-sole-attempt` and `tmp/both-power-empty-cache`. Preflight failure holds. Use normal owner approval. Entry SHA-256 `b80ee2d4c7fd3891d705d9845a86c40c42dcde0e12b6d9ffd856ad788e1803aa`. Manifest SHA-256 `74150021a1faa782d512706741204e257e355d15158ea4cf4c9d21341a21a29b`.

**Unrun PowerShell command**, from the project root only after that decision:

```powershell
& "$env:LOCALAPPDATA\Programs\Python\Python313\python.exe" -I -B -S -X "pycache_prefix=$((Get-Location).Path)\tmp\both-power-empty-cache" tools/dispersion_both/launch.py confirmed-once 74150021a1faa782d512706741204e257e355d15158ea4cf4c9d21341a21a29b
```

Reuse [job guard](../tools/causal_launch/guards.py) and environment. Four tree checks followed by two fixed local object reads, no network, replacements or lazy fetch, 12 seconds per Git process, bounded pipes and no permitted stderr. Exclusive attempt, ticket and consumed marker. Job cap 140 CPU seconds, 200 seconds elapsed, 384 MiB including children. Expect tens of seconds, potentially up to the cap plus startup. Actual geometry could be more expensive. Give run notice. Any start spends permission. Require clean exit, both markers and only the atomically published canonical aggregate. On error or limit preserve generic refusal without staging inspection, diagnostics, retry, recovery or tuning.

## Inventions only

Run `python -I -B -S tools/dispersion_both/benchmark.py test` and `python -I -B -S tools/dispersion_both/check_reader.py`. The latter with `scale` uses a guarded synthetic child. Checks include unequal offsets, constant groups, decoy fields, false and missing memberships, mismatched pins, wrong schema, skew, gaps and normalization. The 351-digit skew test is in the arithmetic suite. Synthetic rejection checks passed 25 faults. The combined realistic group/slot-size rehearsal used invented uneven factors plus artificial shifts, decoys and fake Git transport. It took 24.75 CPU seconds, 24.77 elapsed and about 73.4 MiB peak, matching moderate probabilities and decisions. It is not a worst-case cost guarantee. The live entry point, Git payload commands, actual schema in situ and publication were not exercised. No distribution access or scientific decision is implied.
