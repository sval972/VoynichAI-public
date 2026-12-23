"""Verify released witness group budgets against a hypothetical per-profile capacity."""
import json
from pathlib import Path


def load(study,w):
    return json.loads(Path(f'results/{study}/auditor_{w}.json').read_bytes())


def contribution(rows):
    for k in range(195):
        # In each group, all selected copies require at least one occurrence.
        # At most k of this profile on each face, and at most k of any one form.
        # Covered items on any one face have at most "other" nonfocal entries.
        if all(k*q['panels'] >= q['selected'] and k >= q['largest']
               and q['best_covered'] <= k+q['other'] for q in rows):
            return k
    raise ArithmeticError


def main():
    producer=json.loads(Path('results/preparation/private_panel_bounds.json').read_bytes())['released']
    certificate={}
    for w in producer:
        groups=load('E2315',w)
        for mode,result in producer[w].items():
            areas=load('E2316',w)['up_to_30_'+mode]['pages']
            for metric in ('length','multiplicities'):
                evidence={}
                for group_name,g in groups.items():
                    pages=g['pages']
                    for mult,report in g['measurements'][mode].items():
                        counts=[areas[p]['captions'] for p in pages]
                        assert sum(counts)==report['observed']
                        assert sum(report['per_page'])==report['exceptions']
                        stock=report['optimal_inventory']
                        profiles={}
                        for spelling,number in stock.items():
                            signature=str(len(spelling)) if metric=='length' else ','.join(
                                map(str,sorted([spelling.count(c) for c in set(spelling)])))
                            profiles.setdefault(signature,[]).append(number)
                        for signature,numbers in profiles.items():
                            evidence.setdefault(signature,[]).append(dict(group=group_name,capacity=int(mult)*g['n'],
                                panels=len(pages),selected=sum(numbers),largest=max(numbers),
                                other=sum(stock.values())-sum(numbers),
                                best_covered=max(x-y for x,y in zip(counts,report['per_page'],strict=True))))
                proofs={}
                for k,rows in sorted(evidence.items()):
                    strongest=max(rows,key=lambda row:contribution([row]))
                    value=contribution(rows)
                    assert contribution([strongest])==value
                    proofs[k]=dict(minimum=value,certificate=strongest)
                total=sum(row['minimum'] for row in proofs.values())
                assert total==result[metric]
                certificate[w,mode,metric]=proofs
                print(w,mode,metric,total)
    Path('results/preparation/private_panel_floor_certificate.json').write_text(json.dumps(
        {'/'.join(k):v for k,v in certificate.items()},indent=2)+'\n')


if __name__=='__main__':
    main()
