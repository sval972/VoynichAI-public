from pathlib import Path
from hashlib import sha256
from collections import Counter
import sys, gzip, json
sys.path.insert(0, str(Path.cwd()))
from tools.E684_independent_prior import expected_model, fraction, score
from tools.E684_reverse_prior_oracle import ReversePriorOracle
from tools.E678_independent_supplied import oracle, projected
from tools.E626_independent_literals import read
from tools.run_positional_inventory import load, dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings, check_guard

for p in Path('data/metadata').glob('E684*.json'):
    d = load(p)
    if 'bindings' in d:
        verify_bindings(d['bindings'])
for tag in ['E684_EXACT_PRIOR_QUALIFICATION', 'E684_TRAINING_ONLY_INPUT_SELECTION',
            'E684_FIXED_COUNT_PRIOR_TRAINING', 'E684_EXACT_SOURCE_PRIOR_PREDICTIONS',
            'E684_FROZEN_MODEL_PROBE_EVALUATION']:
    check_guard(tag)

qrows = read('results/E684/v1/QUALIFICATION/all_cases.jsonl.gz')
assert len(qrows) == 1024
paths = questions = 0
for q in qrows:
    brute = oracle(q['codes'], q['key'])
    paths += len(brute['paths'])
    assert q['exhaustive_paths'] == len(brute['paths'])
    for m in q['models']:
        model = expected_model(q['training_strings'], m['model']['order'], q['source_alphabet'])
        assert model == m['model']
        independent = ReversePriorOracle(model)
        status, best, words = independent.solve(q['lattice'])
        result = m['result']
        assert result['status'] == status
        if brute['partial']:
            assert status == 'ABSTAIN_PARTIAL' and result['best_score'] is None
        else:
            scores = {s: score(model, s) for s in brute['strings']}
            assert best == max(scores.values()) == fraction(result['best_score'])
            tops = {s for s, p in scores.items() if p == best}
            assert set(words) <= tops and len(words) == min(2, len(tops))
            assert set(result['top_projected_strings']) <= tops
            assert len(result['top_projected_strings']) == min(2, len(tops))
            for cert in result['top_certificates']:
                independent.certificate(q['lattice'], cert, best)
        questions += 1
print(dict(qualification_questions=questions, exhaustive_paths=paths), flush=True)

pairs = [p for p in read('results/E674/v1/SOURCE/source_alignment.jsonl.gz')[0]['candidate_pairs']
         if p['pair_role'] == 'BODY_FORMAT_CORRESPONDENCE_CANDIDATE']
roles = load('results/E684/v1/TRAIN_INPUT/all_source_row_roles.json')
train = read('results/E684/v1/TRAIN_INPUT/selected_training_rows.jsonl.gz')
by_row = {r['row_index']: r for r in train}
assert len(pairs) == len(roles) == 1769 and len(by_row) == len(train) == 1238
texts = []
skipped = 0
with gzip.open('results/E675/v1/INPUT/all_body_pair_count_ledger.jsonl.gz', 'rb') as handle:
    for i, blob in enumerate(handle):
        pair, role = pairs[i], roles[i]
        expected = 'MODEL_TRAIN_EARLIER_ANSWER' if 1 <= int(pair['page_id']) <= 73 else 'MODEL_PROBE_LATER_PAGES'
        assert role['row_index'] == i and role['parent_pair'] == pair
        assert role['model_role'] == expected and role['page_id'] == int(pair['page_id'])
        assert role['target_row_blob_sha256'] == sha256(blob).hexdigest()
        if expected == 'MODEL_PROBE_LATER_PAGES':
            assert not role['target_parsed_by_training_stage'] and i not in by_row
            skipped += 1
            continue
        answer = json.loads(blob)
        text = answer['answer_views']['LETTER_LITERAL_FOLD_V1']['projected_text']
        assert role['target_parsed_by_training_stage'] and by_row[i]['projected_training_text'] == text
        assert by_row[i]['parent_pair'] == pair and by_row[i]['target_row_blob_sha256'] == sha256(blob).hexdigest()
        texts.append(text)
assert skipped == 531 and len(texts) == 1238 and sum(map(len, texts)) == 46631
key = load('results/E683/v1/SOURCE/supplied_code_relation.json')
extra = sorted({c for vv in key.values() for v in vv if v['kind'] == 'LETTER_OR_CHUNK'
                for c in projected(v['value'])})
assert extra == load('results/E684/v1/TRAIN_INPUT/source_supplied_alphabet.json')
models = load('results/E684/v1/MODELS/frozen_count_models.json')
for name, order in [('U0', 0), ('M2', 2)]:
    assert models[name] == expected_model(texts, order, extra)
priors = {name: ReversePriorOracle(m) for name, m in models.items()}
sources = read('results/E683/v1/SOURCE/all_body_line_lattices.jsonl.gz')
predictions = [json.loads(s) for s in Path('results/E684/v1/PREDICTIONS/all_model_predictions.jsonl').read_text(encoding='utf8').splitlines()]
evaluations = read('results/E684/v1/EVALUATION/all_prediction_evaluations.jsonl.gz')
references = read('results/E683/v1/EVALUATION/all_target_comparisons.jsonl.gz')
assert len(sources) == len(predictions) == len(evaluations) == len(references) == 1769
counts = {g: {n: Counter() for n in models} for g in ['MODEL_TRAIN_EARLIER_ANSWER', 'MODEL_PROBE_LATER_PAGES', 'ALL_DEVELOPMENT']}
paired = {g: Counter() for g in counts}
denom, outside = Counter(), Counter()
certs = singletons = partials = 0
for i, (s, p, e, ref, role) in enumerate(zip(sources, predictions, evaluations, references, roles, strict=True)):
    assert s['row_index'] == p['row_index'] == e['row_index'] == ref['row_index'] == i
    assert s['parent_pair'] == p['parent_pair'] == e['parent_pair'] == ref['parent_pair'] == pairs[i]
    group = role['model_role']
    assert p['model_role'] == e['model_role'] == group
    target = ref['projected_target']
    assert e['projected_reference'] == target
    relation = ref['result']['status']
    assert e['source_relation_outcome'] == relation
    denom[group] += 1; denom['ALL_DEVELOPMENT'] += 1
    bad = relation == 'SUPPLIED_LITERAL_RELATION_MISMATCH'
    outside[group] += bad; outside['ALL_DEVELOPMENT'] += bad
    partials += s['lattice']['any_reachable_unknown']
    singleton = s['source_projected_summary']['projected_uniqueness'] == 'SINGLETON'
    singletons += singleton
    outcomes = {}
    for name, prior in priors.items():
        status, best, words = prior.solve(s['lattice'])
        result = p['prior_predictions'][name]
        assert status == result['status']
        if status == 'ABSTAIN_PARTIAL':
            assert result['best_score'] is None and relation == 'ABSTAIN_PARTIAL'
            outcome, truth_score, membership = status, None, None
        else:
            assert best == fraction(result['best_score'])
            # Lexicographic truncation can retain different representatives of >2 ties.
            assert len(result['top_projected_strings']) == len(words)
            if status == 'UNIQUE_PRIOR_TOP':
                assert result['top_projected_strings'] == list(words)
            for cert in result['top_certificates']:
                prior.certificate(s['lattice'], cert, best); certs += 1
            assert {c['projected_string'] for c in result['top_certificates']} == set(result['top_projected_strings'])
            truth_score = prior.score(target)
            membership = relation == 'SUPPLIED_LITERAL_RELATION_COMPATIBLE'
            if status == 'UNIQUE_PRIOR_TOP':
                outcome = 'UNIQUE_EXACT' if words[0] == target else 'UNIQUE_WRONG'
            else:
                outcome = 'TIE_WITH_TARGET' if membership and truth_score == best else 'TIE_WITHOUT_TARGET'
            if singleton:
                assert list(words) == s['source_projected_summary']['witness_projected_strings']
        er = e['model_results'][name]
        assert er['evaluation_outcome'] == outcome and er['prediction_status'] == status
        assert (None if er['reference_score'] is None else fraction(er['reference_score'])) == truth_score
        assert er['reference_in_supplied_relation'] == membership
        for g in [group, 'ALL_DEVELOPMENT']: counts[g][name][outcome] += 1
        outcomes[name] = outcome
    for g in [group, 'ALL_DEVELOPMENT']:
        paired[g][outcomes['U0'] + ' -> ' + outcomes['M2']] += 1
    if (i + 1) % 400 == 0: print(dict(audited_rows=i+1), flush=True)
summary = load('results/E684/v1/EVALUATION/summary.json')
assert summary['denominators'] == dict(denom)
assert summary['outcome_counts'] == {g: {n: dict(c) for n,c in ms.items()} for g,ms in counts.items()}
assert summary['paired_U0_to_M2_outcomes'] == {g: dict(c) for g,c in paired.items()}
assert summary['reference_outside_relation_by_group'] == dict(outside)
assert partials == 810 and singletons == 85 and certs == 1918
result = dict(all_complete=True, sourcefree_questions=questions, sourcefree_paths=paths,
              training_rows=1238, unparsed_probe_rows_in_training_audit=531,
              training_characters=46631, predicted_rows=1769, exact_model_questions=3538,
              legal_certificates=certs, partial_rows=partials, source_singletons=singletons,
              independent_backward_suffix_optimization=True, no_producer_lm_or_decoder_imports=True,
              probe_counts_excluded=True, all_evaluations_recomputed=True,
              independence_limit='Shares frozen source lattices/projection oracle and serialization; prior E683 separately audited raw source origins.')
dump(Path('results/E684/v1/independent_audit.json'), result)
print(result)
