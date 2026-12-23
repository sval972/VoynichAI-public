from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E232/v1');v=load(O/'validation.json');s=load(O/'summary.json')
assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E232_alternating_key_parse.py')
guards=[check_guard(t) for t in ('E232_alternating_key_parse_v1','E232_independent_alternating_key_parse_v1')]
assert(v['fixtures'],s['instances'],s['searches'],s['full_final_neighbors'])==(62,2070,12420,37260)
table='\n'.join('| '+order+' | '+str(s['global_gaps_by_order'][order])+' | '+str(s['conditional_stops_with_full_improvement_by_order'][order])+' |' for order in ('2','3'))
p=Path('reports/E232_MONOTONE_ALTERNATING_SEARCH_REPORT.md');assert not p.exists()
p.write_text(f'''# E232 — A provably improving key/reading search with explicit stopping limits

2026-10-04. Six correctness gates: **{s['gates']}**. Joint mathematical qualification: **{s['joint_alternating_qualification']}**.

## Question and method

Testing every full-alphabet key swap with a fresh parse is expensive. The new search alternates two exact steps: choose a best reading under the current key; improve the key while holding that reading fixed. It then parses again. The selected path's channel factor is unchanged by letter relabeling, so every accepted step satisfies new full best-path score >= old score * fixed-reading improvement ratio > old score. This is exact monotone ascent of the maximum-path product, without a total-path-mass or combined-plaintext-mode guarantee.

The inverse key supplies the chosen reading's base-label stream. Qualified E220 scores its initial/pair/triple counts within each separate message. Strict best swap and lexical pair ties are fixed before execution. All readings, context/channel factors, ratios, reparsing gains and keys are recorded. Unreadable cases retain zero/no answer and an unknown conditional-convergence status; empty messages contribute the identity score.

## Results and independent checks

All 62 fixtures pass. All **12,420 searches** on 2,070 previously qualified source-free instances match independent literal per-position context calculations, swap choices, inverse/channel factors and full-path references. The audit checks **{s['independent_trajectory_points']:,} trajectory points**, **{s['independent_conditional_proposals']:,} fixed-reading proposals** and **37,260 full endpoint neighbors**. It imports no production scoring/search kernels; exhaustive full-path references come from sealed E229.

| Context order | Endpoints below the global best | Conditional stops with a full-neighbor improvement |
|---|---:|---:|
{table}

There are **{s['accepted_steps_with_strict_reparse_gain']} accepted steps** where reparsing adds a strict improvement beyond the fixed reading, and **{s['zero_unreadable_searches']} unreadable search cases**. The **1,100 conditional stops with full improvements** remain: a key swap may help only after changing the reading. Thus conditional convergence is neither full-key-neighborhood convergence nor global optimality. These are dependent counts in deliberately constructed examples, not probabilities for natural text or Voynich. Trying every six-key starting point also does not establish practical full-alphabet recovery.

Guarded primary **{guards[0]['seconds']:.2f}s**, audit **{guards[1]['seconds']:.2f}s**; no new physical storage errors, prior sealed hashes exact. No corpus/native/CAL/FINAL/GPU/Azure/reset/download/publication/contact.

## Next step and limits

Register the actual-cipher unknown-key benchmark with fixed starts and budget, preserving this stopping limitation. Its zero-loss controls must reproduce the earlier separated-label search; missing boundaries add grouping uncertainty. Include known-answer recovery, wrong-profile/shuffled controls and specified full-neighbor diagnostics. Even success would remain a supplied-family practice result, not a historical key or translation.

## Plain-language explanation

**Question.** Can we improve a guessed key without recalculating every alternative reading for every possible change?

**Approach.** First choose a reading, then improve the key for that reading, then consider the readings again. We prove that every accepted step improves the score and check tiny examples exhaustively.

**Findings.** Every calculation checks out, but 1,100 searches stop while a better key-and-reading combination is still nearby.

**Limitations.** A stopped search can still be wrong. The score also does not certify meaning or show how Voynich was written.

**Next step.** Test the search on encrypted practice passages with an unknown key and uncertain grouping, while measuring its remaining failures.

[Protocol](../experiments/E232_alternating_key_parse_protocol_v1.md), [summary](../results/E232/v1/summary.json), [endpoint certificates](../results/E232/v1/endpoint_certificates.json).
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_sha256=sha(__file__),numeric_facts=s,plain_language=True,conditional_full_global_limits_retained=True))
note='E232 monotonealternation qualified:62fixtures/12420searches/15870literaltrajectorypoints/35298fixedreadingproposals/37260fullneighbors exact. Conditionalstopswithfullimprovements1100/globalgaps1330 retained; not full/globalconvergence or recovery.'
n=seal('E232',p.as_posix(),note,['src/statistics/alternating_channel_key.py','tests/test_alternating_channel_key.py'],'source-free exact monotone alternating best-path search; conditional stopping expressly weaker than full/global optimum; no recovery claim');print(dict(status='sealed',paths=n))
