"""E063: exact same-view bag compatibility, without choosing a candidate."""
from collections import Counter, defaultdict
from fractions import Fraction
CATEGORIES = ('no_candidate', 'unique_correct', 'unique_wrong', 'ambiguous_target_present', 'ambiguous_target_absent')

def bag(word):
    if not word:
        raise ValueError('Empty normalized word')
    return tuple(sorted(Counter(word).items()))

def lexicon(words):
    counts = Counter(words)
    groups = defaultdict(list)
    for word in sorted(counts):
        groups[bag(word)].append(dict(word=word, fit_count=counts[word]))
    return dict(groups)

def classify(target, candidates):
    words = [c['word'] for c in candidates]
    assert len(words) == len(set(words))
    present = target in words
    if not words:
        category = 'no_candidate'
    elif len(words) == 1:
        category = 'unique_correct' if present else 'unique_wrong'
    else:
        category = 'ambiguous_target_present' if present else 'ambiguous_target_absent'
    return category, present

def fit_and_queries(old, new):
    fitting = {}
    views = sorted({s['view'] for s in old})
    for view in views:
        records = [s for s in old if s['view'] == view and s['role'] == 'fit']
        assert {s['book'] for s in records} == {'GEN', 'EXO'}
        words = [w for s in records for b in s['blocks'] for w in b['words']]
        ids = [i for s in records for b in s['blocks'] for i in b['token_ids']]
        assert len(words) == len(ids) == len(set(ids)) == 10000
        fitting[view] = dict(words=words, token_ids=ids)
    queries = []
    seen = set()
    for batch, source in [('B055', old), ('B057', new)]:
        for s in source:
            if s['role'] == 'fit':
                assert batch == 'B055'
                continue
            assert s['book'] in ('LEV', 'NUM', 'DEU')
            assert s['role'] == ('calibration' if s['book'] == 'LEV' else 'evaluation')
            for b in s['blocks']:
                assert len(b['words']) == len(b['token_ids']) == 500
                assert set(b['token_ids']).isdisjoint(fitting[s['view']]['token_ids'])
                for token_id in b['token_ids']:
                    key = (s['view'], token_id)
                    assert key not in seen
                    seen.add(key)
                queries.append(dict(batch=batch, view=s['view'], candidate=s['candidate'], book=s['book'], role=s['role'], block=b['index'], words=b['words'], token_ids=b['token_ids']))
    assert len(views) == 8 and len(queries) == 192
    return fitting, queries

def summarize(rows):
    counts = Counter(r['category'] for r in rows)
    n = len(rows)
    hits = n - counts['no_candidate']
    covered = sum(r['target_in_vocabulary'] for r in rows)
    misleading = counts['unique_wrong'] + counts['ambiguous_target_absent']
    assert covered == counts['unique_correct'] + counts['ambiguous_target_present']
    assert hits - covered == misleading
    blocks = defaultdict(list)
    for r in rows:
        blocks[(r['batch'],r['view'],r['book'],r['block'])].append(r)
    equal = {}
    for category in CATEGORIES:
        value = sum((Fraction(sum(r['category']==category for r in b), len(b)) for b in blocks.values()), Fraction(0)) / len(blocks)
        assert value == Fraction(counts[category], n)
        equal[category] = [value.numerator, value.denominator]
    return dict(n=n, blocks=len(blocks), categories={k:counts[k] for k in CATEGORIES}, bag_hits=hits, target_coverage=covered, oracle_ceiling=covered, misleading_hits=misleading, candidate_count_total=sum(len(r['candidates']) for r in rows), max_candidates=max(len(r['candidates']) for r in rows), query_types=len({r['target'] for r in rows}), query_bags=len({tuple(tuple(x) for x in r['bag']) for r in rows}), equal_block_rates=equal)
