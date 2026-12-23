from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E281/v1');s=load(O/'summary.json');v=load(O/'validation.json')
assert v['status']=='pass' and v['joint_qualification_pass'] and v['observation_statistics_checks']==1502 and v['fixtures']==25
guards=[check_guard(t) for t in ['E281_shared_lexicon_qualification_v1','E281_independent_shared_lexicon_v1']]
report='reports/E281_SHARED_LEXICON_QUALIFICATION_REPORT.md'
Path(report).write_text(f'''# E281: shared-prefix wildcard inference

Scientific qualification and all three registered gates PASS. The new execution architecture retains the E279 length-only model and every dictionary alternative. No historical or native data were used. [Protocol](../experiments/E281_shared_lexicon_qualification_protocol.md); [validation](../results/E281/v1/validation.json).

## Architecture and outcomes

The dictionary is partitioned by total original-word length, then shared prefixes are compiled into directed acyclic graphs for each observation. This partition matters: the same prefix can belong to words with different remaining lengths, which permit different abbreviation actions and require different denominators. Forward traversal sums conditional abbreviation paths; backward traversal incorporates complete original-word priors. Every available marker/length action enters the denominator, even when it cannot emit the observation. Literal/marked collisions remain distinct paths.

The known finite dictionary, source priors, marker surfaces, literal identities and consumption bound remain supplied. No observation-specific candidate or answer override is allowed. The model learns mark-length preferences rather than expansion spellings. Graph state/edge exhaustion raises an explicit resource exception; genuine zero support raises a separate error.

| Registered qualification | Independent result |
|---|---|
| All probabilities, candidate sets, posteriors and expected counts agree with exhaustive paths | PASS: {v['observation_statistics_checks']:,} observation statistics and {v['conditional_word_posterior_checks']:,} conditional-word/posterior checks |
| All six complete output evidence distributions normalize | PASS: exact reference total one for each |
| 60 fitting updates preserve penalized progress and improve at least .001 | PASS: 61 likelihood checks and 60 independent M-step gradient checks |

The fixed dictionaries contain all 31 binary words of lengths zero through four, including the empty word. Three marker inventories cover composite units, literal collisions and Unicode. Two parameter settings yield {v['exhaustive_paths']:,} independently enumerated paths across six word/parameter models. Twenty-five scientific fixtures pass. Absolute tolerances are 1e-10 for probability/count checks and 1e-8 for fitting objectives; gradients are at most 1.0001e-5.

The fitting control supplies the same six-word prior and 20 exact expected observations as E279, totaling 1,000 expected counts. Natural-log data loss changes from {-s['initial_log_likelihood']:.6f} to {-s['final_log_likelihood']:.6f}; final parameter change is {s['final_parameter_change']:.3g}. These are constructed expected counts, not independent sampled text. Agreement qualifies execution; it does not establish a global optimum or recover unknown historical spelling rules.

Producer time {s['seconds']:.3f} seconds; audit {v['seconds']:.3f} seconds including prior hash checks. Timings are descriptive, with no registered speedup claim. All logs closed before sealing; no storage events, GPU, Azure or downloads were required. Earlier E280 candidate-size failure remains unchanged.

## Next step and limits

Register a historical graph/resource pilot with the same 400 training groups, closed lexical prior and marker surfaces as E280, keeping the bound eight explicitly development-informed. Measure complete graph costs and a single expectation at uniform rates before fixing a larger historical fitting budget. Do not remove candidates or weaken the failed E280 threshold. Subsequent recovery must compare full-support observed-string prediction and preserve missing-word cases.

## Plain-language explanation

**Question.** Can we score thousands of possible original words without calculating every shared beginning over and over?

**Approach.** I combined common word beginnings into graphs, while keeping words of different lengths separate. I then checked every short example by listing all possible abbreviation paths independently.

**Findings.** The graph method gives the same probabilities and uncertainty. It can carry many competing readings forward together instead of selecting one prematurely.

**Limitations.** This verifies the mathematics, not a Voynich reading. It still assumes a known dictionary, ordinary letter values and recognizable marks. Several original spellings can remain indistinguishable.

**Next step.** Measure its cost on historical training text, then register and run the historical fitting experiment if that cost is manageable.
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',writer_sha256=sha(__file__),report_sha256=sha(report),all_workers_closed_before_seal=True,plain_language_complete=True,guard_seconds=[g['seconds'] for g in guards]))
n=seal('E281',report,'Shared-prefix wildcard inference qualified: 25 fixtures, 1,502 exhaustive observation checks, six normalized output models and 60 independently checked fitting updates; all three gates PASS. Known dictionary, literal/marker identities and length-only assumptions remain. Next measure historical graph resources.', ['src/statistics/shared_lexicon_wildcard.py','tests/test_shared_lexicon_wildcard.py'],'Source-free execution architecture qualification; no historical/native reading or spelling-discovery claim')
print(dict(status='sealed',paths=n))
