from pathlib import Path
from collections import Counter
from fractions import Fraction as F
from hashlib import sha256
import sys, time, json
sys.path.insert(0, str(Path.cwd()))
from tools.run_positional_inventory import load, dump, sha, readgz, prior_checks
from tools.E280_independent_support import recognizer, fixtures

T = time.perf_counter(); O = Path('results/E280/v1')
reg = load('data/metadata/E280_preregistration.json')
audit = load('data/metadata/E280_audit_registration.json')
for p, h in audit['code'].items(): assert sha(p) == h
for p, h in {**reg['code'], **reg['inputs'], reg['protocol']: reg['sha256']}.items(): assert sha(p) == h
assert not (O/'validation.json').exists() and not (O/'incomplete.json').exists()
source = readgz('data/processed/E013/v1/aligned_records.jsonl.gz')
models = [m for m in readgz('results/E267/v1/fold_models.jsonl.gz') if m['variant'] == 'FULL_POSITION']
selection = load('results/E278/v1/fit_selection.json')
rows = readgz(O/'candidate_rows.jsonl.gz'); lexicons = readgz(O/'fold_lexicons.jsonl.gz')
progress = [json.loads(line) for line in (O/'candidate_rows_progress.jsonl').read_text(encoding='utf-8').splitlines()]
assert rows == progress and lexicons == readgz(O/'fold_lexicons_progress.jsonl.gz')
resources = load(O/'fold_resources.json'); assert resources == load(O/'fold_resources_progress.json')
assert len(rows) == 400 and len(lexicons) == len(resources) == 5
fixture_checks = fixtures(); word_checks = 0; positive_checks = 0; occurrences = 0
for m, s, lex, resource in zip(models, selection, lexicons, resources):
    fold = m['fold']; assert s['fold'] == lex['fold'] == resource['fold'] == fold
    ranked = sorted(m['fitting_source_indices'], key=lambda i:(sha256(b'E278-unpaired-fit-v1\0'+source[i]['record_id'].encode()).digest(),i))[:100]
    assert ranked == s['source_indices'] and not set(ranked) & set(m['target_source_indices'])
    wc = Counter(source[i]['dipl'] for i in m['fitting_source_indices'])
    units = tuple(sorted({e[2] for e in m['model']['markers']}))
    den = 2 * sum(wc.values()) + len(wc)
    assert lex['word_counts'] == [dict(word=w,count=n) for w,n in sorted(wc.items())]
    assert lex['marker_units'] == list(units) and lex['maximum_consumption'] == 8 and lex['lexical_denominator'] == den
    groups = sorted(Counter(source[i]['facs'] for i in ranked).items())
    actual = [r for r in rows if r['fold'] == fold]
    assert [(r['surface'],r['count']) for r in actual] == groups
    # Independent full finite-lexicon scan; length pruning is inside the Boolean recognizer.
    for row in actual:
        accept = recognizer(row['surface'], units, 8)
        expected = tuple(w for w in sorted(wc) if accept(w)); word_checks += len(wc)
        if row['status'] == 'COMPLETE':
            assert row['candidates'] == list(expected)
            assert F(*row['lexical_prior_mass']) == F(sum(2*wc[w]+1 for w in expected),den)
            assert 0 < row['visited_states'] <= 150000 and len(expected) <= 100000
            positive_checks += len(expected)
        else:
            assert row['status'] == 'RESOURCE_LIMIT' and row['candidates'] is None
        assert row['seconds'] >= 0; occurrences += row['count']
        dump(O/'audit_progress.json',dict(fold=fold,scanned_words=word_checks,candidate_checks=positive_checks,seconds=time.perf_counter()-T))
        if time.perf_counter()-T > 1800: raise RuntimeError('frozen 30-minute audit cap; no complete claim')
    # The census trie node number is independently the count of unique prefixes.
    assert resource['lexicon_words'] == len(wc) and resource['trie_nodes'] == len({w[:i] for w in wc for i in range(len(w)+1)})
    assert resource['observed_groups'] == len(groups) and resource['occurrences'] == 100 and resource['seconds'] >= 0
    print(dict(fold=fold,scanned_words=word_checks,candidate_checks=positive_checks,seconds=time.perf_counter()-T),flush=True)
s = load(O/'summary.json'); complete = [r for r in rows if r['status'] == 'COMPLETE']
bindings = sum(len(r['candidates']) for r in complete); maximum = max([0]+[len(r['candidates']) for r in complete]); empty = sum(not r['candidates'] for r in complete)
pred = dict(all_400_groups_complete_without_limits=len(complete)==400,all_selected_training_observations_supported=len(complete)==400 and empty==0,candidate_budget_max10000_total500000=len(complete)==400 and maximum<=10000 and bindings<=500000)
assert s['predictions'] == pred and s['joint_operational_pass'] == all(pred.values())
for field, expected in dict(groups=400,completed_groups=len(complete),resource_limit_groups=400-len(complete),empty_support_groups=empty,total_candidate_bindings=bindings,max_candidates_per_observation=maximum,training_occurrences=occurrences,max_visited_states=max(r['visited_states'] for r in complete)).items(): assert s[field] == expected
assert s['fold_resources'] == resources and s['seconds'] >= max(r['seconds'] for r in resources)
f = load(O/'fixtures.json'); assert f['tests'] == 24 and f['pass_'] and f['errors'] == f['failures'] == 0
old = prior_checks()
dump(O/'validation.json',dict(status='pass',code=audit['code'],source_selection_occurrences=occurrences,complete_candidate_sets=400,full_lexicon_membership_checks=word_checks,candidate_prior_checks=positive_checks,independent_recognizer_fixture_checks=fixture_checks,prior_unique_hash_checks=len(old),operational_predictions=pred,no_producer_channel_or_trie_in_reference=True,seconds=time.perf_counter()-T))
print(dict(status='verified',lexicon_checks=word_checks,candidates=positive_checks,predictions=pred))
