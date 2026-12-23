"""Check twins, release decisions and held denominators from the saved experiment."""
from collections import Counter
import json
from pathlib import Path


def main():
    rows = json.loads(Path('results/preparation/relative_key_challenge.json').read_bytes())
    assert len(rows) == 432
    lookup = {(r['language'], r['phase'], r['block'], r['reader'], r['kind']): r for r in rows}
    assert len(lookup) == len(rows)
    summary = {}
    for (language, phase, block, reader, kind), r in lookup.items():
        identity = lookup[language, phase, block, reader, 'unchanged']
        assert identity['base'] == 750 and identity['new_base'] == r['new']
        assert identity['new_type_base'] == r['new_types']
        assert r['new_types'] <= r['new'] <= 750
        assert r['exact'] == (r['truth'] == r['mapping'])
        if phase == 'cal':
            continue
        threshold = max([0.] + [lookup[language,'cal',i,reader,'unchanged']['gain'] for i in range(6)])
        assert r['threshold'] == threshold
        release = r['proposed'] and r['gain'] > threshold + 1e-12
        assert r['released'] == release
        c = summary.setdefault((language, phase, reader, kind), Counter())
        c['exact' if release and r['exact'] else 'wrong' if release else 'abstain'] += 1
        c['unseen tokens'] += r['new']
        c['recovered tokens'] += r['new_correct' if release else 'new_base']
        c['unchanged tokens'] += r['new_base']
        c['unseen types'] += r['new_types']
        c['recovered types'] += r['new_type_correct' if release else 'new_type_base']
    for k,c in sorted(summary.items()):
        assert c['exact'] + c['wrong'] + c['abstain'] == 6
        print(' '.join(k), dict(c))


if __name__ == '__main__':
    main()
