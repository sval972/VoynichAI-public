from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E239/v1');s=load(O/'summary.json');v=load(O/'validation.json');c=s['search_counts']
assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E239_partial_key_bound.py') and v['fixtures']==83 and s['joint_mathematical_qualification']
guards=[check_guard(t) for t in ('E239_partial_key_bound_v1','E239_independent_partial_key_bound_v1')]
table=[]
for order in (2,3):
    for objective in ('total_mass','best_path_product'):
        tag=f'{order}|{objective}|width1|cap64|'
        table.append(f'| {order} | {objective} | {c[tag+"certified"]} | {c[tag+"global_gap"]} | {c[tag+"uncertified_global"]} |')
narrow_gap=sum(n for k,n in c.items() if '|width1|cap64|global_gap' in k);narrow_uncert=sum(n for k,n in c.items() if '|width1|cap64|uncertified_global' in k);narrow_cert=sum(n for k,n in c.items() if '|width1|cap64|certified' in k)
assert (narrow_gap,narrow_uncert,narrow_cert)==(1006,516,2618)
p=Path('reports/E239_PARTIAL_KEY_BOUND_REPORT.md');assert not p.exists()
p.write_text(f'''# E239 — Safe score limits for unfinished keys and honest search certificates

2026-10-04. All seven registered mathematical gates pass. This is source-free algorithm qualification, not a manuscript reading or a practical 23-letter recovery result.

## Question and method

Can we put a safe upper limit on the scores of every completion of a partially specified key? We reuse E229's unchanged three-letter ambiguity grid: 2,070 instances spanning two/three-character context, three positive profiles, three boundary-loss rates, empty/unreadable/tied cases and 115 one/two-message requests. All six complete keys are already exhaustively audited.

For each context factor, the new relaxation chooses the largest table weight consistent with fixed assignments inside that factor. It respects repeated-letter equality and distinct-letter inequality, but deliberately ignores assignments outside the factor. Different factors may choose incompatible completions. These choices make the limit generous, preserving safety. Exact rational sum/max arithmetic combines the relaxed weights on the existing compiled base graph.

Every full key is a permitted local completion. Fixing another assignment can only shrink those local choices. At a complete key the limit is the original score exactly. This proof does not assume normalized weights or negative log terms. It applies to the chosen ideal graph objective, not the original dependent finite-deck likelihood or the combined mass of the most likely whole plaintext.

## Exhaustive qualification

The independent verifier imports neither the new bound module nor a compiled/sparse/channel graph implementation. It literally enumerates component paths and separately maximizes local letter assignments.

- **83 scientific fixtures** pass.
- **70,380 partial-map bound records** exactly match literal enumeration, covering **456,144 positive path evaluations**.
- **198,720 compatible-completion objective comparisons** satisfy the envelope.
- **130,410 refinement edges**, checked under both objectives (**260,820 comparisons**), never increase the bound.
- **24,840 full-key objective checks** equal sealed E229 scores exactly.
- **12,420 deterministic search traces** match independent replay, including cap and discarded-branch accounting.

The search begins with an identity-key incumbent, assigns base indices in order, and retains a fixed-width frontier. It records the largest discarded and unexpanded score limits. It certifies the best score only when those limits cannot beat the incumbent. Equality pruning does not establish the lexicographically smallest global key, uniqueness, every optimal key, meaning or language.

## What the small search reveals

All **4,140 width-six/cap64 runs** certify the exact chosen global score. Six is sufficient for this tiny alphabet; this is not evidence that the same width suffices for 23 letters.

The width-one runs have **1,006 below-global endpoints**, **516 global endpoints that remain uncertified**, and **2,618 certified global endpoints**. The certificate never labels a below-global score as globally optimal. An uncertified result can still happen to be correct, which is why the score interval matters.

Each row contains 1,035 toy instances. These are controlled algorithm cases, not independent language samples.

| Context order | Objective | Certified global, width1 | Below global | At global but uncertified |
|---:|---|---:|---:|---:|
{chr(10).join(table)}

The cap-one arms retain only the initial incumbent/root check; their intervals still enclose every true global score. Empty, unreadable and some tied cases can be certified immediately. No missing branches are silently treated as exhausted. The root relaxation is strictly loose in 426 instances per order for total mass and 366 per order for best-path score, so safety does not mean tightness.

## Scope, operations and next step

All input hashes and previous seals pass. Guarded primary {guards[0]['seconds']:.2f}s and audit {guards[1]['seconds']:.2f}s completed without physical storage events. No source, native/CAL/FINAL text, new corpus, GPU, Azure, reset, publication or researcher contact entered E239.

Partial-key beams and exact optimization are established prior art: see [LR015](../literature/notes/LR015_JOINT_DECIPHERMENT_REVIEW.md). The local qualified contribution is this bound/graph contract and its explicit failure accounting; research novelty remains unestablished.

Next separately register a controlled larger-key diagnostic. E233's fixed English endpoint resisted every two-letter swap despite a higher-scoring true key; a full three-cycle neighborhood can test whether a larger move escapes that particular trap. Safe bounds can skip candidates that provably cannot improve the selected score. Full-neighborhood and bound audits must precede any efficiency or recovery claim. The ongoing E236 score intervention remains unchanged.

## Plain-language explanation

**Question.** Can we tell whether a key search has really found the best score, instead of merely getting stuck?

**Approach.** We used very small practice puzzles where every key can be checked. For an unfinished key, we calculated a generous score limit and recorded what remained unchecked when the search narrowed or stopped early.

**Findings.** Every limit was safe. A broad search solved all the small score puzzles. A narrow search often missed the best score, and our certificate correctly withheld a success claim in those cases.

**Limitations.** The puzzles have only three letters. Even a proven best score can correspond to the wrong text if the scoring model is inadequate. This does not decipher Voynich.

**Next step.** Test larger moves on the already documented practice-text search trap, keeping the scoring failure and historical uncertainty separate.

[Protocol](../experiments/E239_partial_key_bound_protocol_v1.md), [results](../results/E239/v1/summary.json), [independent audit](../results/E239/v1/validation.json).
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_sha256=sha(__file__),plain_language=True,narrow_failures_preserved=narrow_gap,uncertified_global=narrow_uncert,score_only=True))
n=seal('E239',p.as_posix(),'E239 partial-key score bound qualified:83 fixtures/70380 literal bounds/456144 paths/198720 completion checks/130410 monotone refinement edges/12420 independent searches exact. All4140 width6 tiny searches certified; width1 has1006 global gaps and516 uncertified global endpoints. Score certificates only, no practical or native recovery.', ['src/statistics/partial_channel_key_bound.py','tests/test_partial_channel_key_bound.py'],'source-free safe partial-key graph bound; exhaustive small search certification and failure accounting, no native or 23-letter recovery')
print(dict(status='sealed',paths=n))
