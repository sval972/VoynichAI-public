"""Independent check of the exhibited keys using only ledger strings and starts."""
from collections import Counter
import csv
from pathlib import Path
import json

def main():
    doc=json.loads(Path('results/feasibility/book_iii_side_key.json').read_bytes())
    with Path('results/E2373/strasbourg_1613_row_lookup.tsv').open(encoding='utf8') as f:
        rows=list(csv.DictReader(f,delimiter='\t'))
    real=[set() for _ in range(132)]
    for r in rows:
        if not r['uncertainty']:
            real[3*(int(r['scan'])-465)+int(r['column'])-1].add(r['collation_reading'])
    for e in doc['examples'].values():
        names=e['names']
        assert len(names)==len(set(names.values()))
        assert set(names)=={str(t) for line in e['lines'] for t in line}
        assert len(e['starts'])==len(e['lines'])
        for line,start in zip(e['lines'],e['starts']):
            for offset,t in enumerate(line):
                c=(start+offset)%132
                if e['order'] and c in (36,37):
                    c=73-c
                assert names[str(t)] in real[c]
    records=doc['records']
    assert len({(r['seed'],r['side']) for r in records})==len(records)==170
    for name in ('genuine','hard','independent','swap'):
        print(name,dict(Counter(r[name] for r in records)))
    print('Confirmed exhibit count',len(doc['examples']))

if __name__=='__main__':
    main()
