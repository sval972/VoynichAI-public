from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import check_guard,seal
O=Path('results/E280/v1');s=load(O/'summary.json');v=load(O/'validation.json')
assert v['status']=='pass' and v['complete_candidate_sets']==400 and v['candidate_prior_checks']==s['total_candidate_bindings']
guards=[check_guard(t) for t in ['E280_wildcard_training_census_v1','E280_independent_wildcard_census_retry_v1']]
failed=load('logs/storage_resume_2026_10_03/E280_independent_wildcard_census_v1_guard.json')
assert failed['worker_returncode']!=0 and not failed['storage_events'] and failed['stop_reason'] is None
report='reports/E280_WILDCARD_TRAINING_RESOURCE_REPORT.md'
Path(report).write_text(f'''# E280: historical wildcard candidate census

The complete search and independent audit pass, but the registered joint operational budget fails. No historical fitting, held-page decoding or native analysis was performed. [Protocol](../experiments/E280_wildcard_training_resource_protocol.md); [validation](../results/E280/v1/validation.json).

## Question and scope

Can we remove supplied abbreviation expansion spellings while retaining manageable, complete historical candidate sets? The five existing E278 selections supply 500 training occurrences grouped into 400 observed strings. Literal letter identities, known marker surfaces, a closed expanded-word dictionary and language identity remain supplied. Maximum consumption eight is informed by earlier development inspection. This is not unsupervised source discovery.

Every mark can stand for any one to eight original characters. We retain every compatible dictionary word and its exact count-plus-one-half source-prior mass. Resource exhaustion and genuine zero support are separate outcomes. Training source-word frequencies contain aggregate editorial information; occurrence-level original words or expansion paths do not control inverse eligibility.

## Registered results

| Prediction | Outcome |
|---|---|
| All 400 groups complete without resource limits | PASS: 400 complete, zero resource limits |
| Every selected training observation supported | PASS: zero empty sets; a schema check rather than semantic evidence |
| Maximum candidates at most 10,000 and total at most 500,000 | FAIL: maximum {s['max_candidates_per_observation']:,}; total {s['total_candidate_bindings']:,} |

The most permissive observation accepts an entire 12,675-word fold dictionary. There are {s['total_candidate_bindings']:,} candidate bindings in total; the largest visited inverse search has {s['max_visited_states']:,} states. Fold dictionaries contain 11,593–12,675 words. The producer took {s['seconds']:.3f} seconds, and the independent audit took {v['seconds']:.3f} seconds including prior-seal checks. Operational failure is preserved; no candidate restriction or larger post-hoc threshold is adopted.

## Independent verification and limitations

The audit reconstructs all source selections, marker inventories, word counts and exact prior sums. It scans every fold dictionary with a separate literal/wildcard Boolean segmentation recurrence, without the producer trie or channel. All 400 complete candidate sets and {v['candidate_prior_checks']:,} positive bindings agree across {v['full_lexicon_membership_checks']:,} dictionary membership checks. Independent exhaustive fixtures cover {v['independent_recognizer_fixture_checks']:,} word/output cases; the producer's 24 qualified scientific fixtures pass. Unique-prefix counting checks trie sizes; timings are retained as measured values, not deterministic predictions.

The first registration failed on a Path/string API mismatch. An erroneously launched audit then stopped at its missing-registration check before any candidate scan. Both startup failures are documented; the corrected registration was committed before the successful scan. Primary results, scientific reference and thresholds were unchanged. All worker logs are closed before this seal; no physical storage events occurred.

No candidate recovery score, expansion spelling, source language or Voynich reading follows. A closed dictionary excludes new words, and a length-only mark cannot distinguish all spellings. Support can increase merely because the model becomes permissive.

## Next architecture

Register a separate qualification of shared-prefix marginalization, which sums original-word/path probabilities on a dictionary graph rather than repeatedly walking each complete word. Partition prefixes by total original length so the remaining-length action normalization stays correct. Preserve literal/marker collisions, compound marks, empty originals, full candidate alternatives and explicit resource exceptions. This changes execution architecture, not candidate eligibility. Only after source-free independent qualification should a new historical fit be registered.

## Plain-language explanation

**Question.** How difficult is it to search for original words when we stop telling the model what each abbreviation means?

**Approach.** I allowed each known mark to replace any short stretch of letters, searched the complete training dictionary, and checked the answers using a separately written search.

**Findings.** The search is fast and correct. However, one short observation can match every word in the dictionary. That is ambiguity, not a discovered reading, and it fails the candidate-size budget we set beforehand.

**Limitations.** We still know ordinary letter values, marks and the source language in this historical control. We do not have those advantages for Voynich. No manuscript text was deciphered here.

**Next step.** Build and independently check a method that can score many shared word prefixes together. Then test whether learning mark lengths actually recovers historical originals and predicts the observed text.
''',encoding='utf-8')
dump(O/'report_validation.json',dict(status='pass',writer_sha256=sha(__file__),report_sha256=sha(report),all_workers_closed_before_seal=True,guard_seconds=[g['seconds'] for g in guards],plain_language_complete=True,operational_failure_preserved=True))
n=seal('E280',report,'Historical wildcard census independently verified: 400 complete training candidate sets, 129,788 bindings, zero resource limits or empty sets. Maximum 12,675 exceeds registered 10,000 budget; joint operational gate FAIL. No fitting or target/native decoding. Next qualify shared-prefix inference.',[],'Historical exposed-development training-only wildcard resource census; closed source lexicon and literal/marker identities supplied; failed operational gate retained')
print(dict(status='sealed',paths=n))
