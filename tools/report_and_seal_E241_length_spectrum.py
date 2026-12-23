from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E241/v1');s=load(O/'summary.json');v=load(O/'validation.json');assert v['status']=='pass' and v['verifier_sha256']==sha('tools/verify_E241_length_spectrum.py') and v['fixtures']==61 and s['joint_mathematical_qualification'];guards=[check_guard(t) for t in ('E241_length_spectrum_v1','E241_independent_length_spectrum_v1')];assert guards[1]['direct_base_runtime']
p=Path('reports/E241_LENGTH_SPECTRUM_REPORT.md');assert not p.exists();p.write_text(f'''# E241 — Exact separation of reading scores by plaintext length

2026-10-04. All six mathematical gates pass. This is source-free parser qualification; no plaintext length, stopping prior or translation is inferred for Voynich.

## Question and method

Earlier character normalization changed competition between readings of different lengths. We now retain a separate score/count/lexical bucket for every possible length. Forward states preserve both the recent base letters and the emitted length. Prefixes merged in a state have equal lengths, so their lexical comparisons remain valid when a common continuation is appended.

The unchanged E227 toy book, three positive profiles, two context orders, three boundary-loss rates and disabled-channel comparison give **7,752 queries**. Each is parsed under original weights and weights divided by23, producing **15,504 short spectra**. We do not choose the true length or fit a length distribution.

## Verified findings

- **61 scientific fixtures** pass.
- **15,672 short length buckets** exactly match independent literal grouping of **103,524 positive component paths**. The two scales reuse the same paths; these are not independent new samples.
- Recombining buckets exactly reconstructs all **7,752 sealed E227 results**, including path counts, total mass, single-path optimum, tied counts, lexical extrema and selected-string mass.
- At every fixed length L, dividing each character factor by23 multiplies score and mass by23^-L. Paths, winners, lexical extrema and within-length conditional masses remain identical. This is a cancellation identity, not a new language-recognition result.
- All **306 numeric buckets** across six100-glyph spectra match an independent literal-component recurrence. **18 fixed first/middle/last-length selected strings** have independently verified combined mass and best weight. Aggregate numeric results reproduce the corresponding old100-glyph cases.

Empty strings have a length-zero identity bucket. Unknown/unreadable queries have no bucket; asking for an absent length yields an explicit zero-path record. Boundaries, disabled factors and context resets remain exact. No missing cases are dropped to improve the totals.

## Verification limits and operations

The independent verifier imports no production length graph. Short cases use exhaustive literal component paths, so all reported fields are checked. Long cases independently qualify all numeric counts/masses/best weights/counts, but **full independent long lexical extrema and all long selected masses remain unqualified**. Only the18registered selected-string checks are independently verified.500glyph performance and native decoding are outside this experiment.

Guarded primary {guards[0]['seconds']:.2f}s and audit {guards[1]['seconds']:.2f}s; no storage events, all prior hashes exact. The audit used OP001's qualified direct-base runtime guard, avoiding the Windows virtualenv launcher indirection. The actual Python version is unchanged,144compatibilityfixtures pass, and virtualenv package paths/cache/temp remain explicit inside the project. The earlier guard and its launcher limitation remain preserved; this does not qualify arbitrary long child processes.

No new source, native/CAL/FINAL/public text, model fitting, GPU, Azure, reset, publication or researcher contact entered E241.

## Next step

Separately register E242's supplied-length known-key practice diagnostic. Its solver would receive the known120-character length, which is extra information. Any improvement would isolate a length-related reading failure; it would not establish a learned stopping model, language identity or usable Voynich decoder. Preserve E235's wrong-profile equality/regression and E238's negative emission result.

## Plain-language explanation

**Question.** Does our parser handle competing readings of different lengths correctly?

**Approach.** We separated small practice-puzzle readings by their number of letters, then checked each group against every possible reading. We also checked that combining the groups recovers the old answer.

**Findings.** Every check passed. Within a fixed length, the earlier character-scale correction leaves the chosen reading unchanged; it only changes the numeric score by a predictable factor.

**Limitations.** We have not discovered the manuscript's true message lengths. The larger tests verify the numeric calculations, with stated limits on independent checks of every chosen string.

**Next step.** Give a known-key practice decoder the true message length and test whether that extra information fixes its remaining error. Keep that advantage explicit.

[Protocol](../experiments/E241_length_spectrum_protocol_v1.md), [results](../results/E241/v1/summary.json), [audit](../results/E241/v1/validation.json).
''',encoding='utf-8');dump(O/'report_validation.json',dict(status='pass',report_sha256=sha(p),writer_sha256=sha(__file__),plain_language=True,length_information_not_inferred=True,long_verification_limits_retained=True))
paths=['src/statistics/length_conditioned_channel_graph.py','tests/test_length_conditioned_channel_graph.py','experiments/E242_supplied_length_design_brief.md','tools/run_with_storage_base_guard_v2.py','results/OP001/v1/runtime_validation.json','logs/project_state_archives/PROJECT_STATE_pre_E241_parallel.md','logs/project_state_archives/ROADMAP_pre_E241_parallel.md','logs/project_state_archives/PROJECT_STATE_pre_E241_audit.md','logs/project_state_archives/ROADMAP_pre_E241_audit.md']
n=seal('E241',p.as_posix(),'E241 exact length spectra qualified:61fixtures/15504short spectra/15672literal buckets/103524paths/7752old aggregates/306long numeric buckets/18selected checks exact. Fixed-length scaling cancels; no inferred length or native recovery; full independent long lex/allselected masses unqualified.',paths,'source-free exact length conditioning and scale invariance; known plaintext length not supplied or inferred; limited long numeric qualification');print(dict(status='sealed',paths=n))
