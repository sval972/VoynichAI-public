"""Source-deletion audit of a hand-entered documentary table only."""
from pathlib import Path
import csv
import io
import sys
from datetime import date

BASE=Path(__file__).resolve().parents[1]/'reports/custody'
TESTS={
    'Prague1639':[{'A1'}],
    'covering_reference':[{'A2'},{'A3b'}],
    'pre1666_inquiry_bound':[{'A5'}],
    'carrier_year_tension':[{'A5','A6'}],
    'imperial_lot_chain':[{'B1','B2','B3'}],
    'reported_J31':[{'C5'}],
    'Vatican_cases':[{'C4'}],
    'standard_purchase_year':[{'D1b'}],
    'Chicago_item_and_event':[{'D2','D3'}],
    'probate_correction':[{'D5','D5b','D6b'}],
    'purchase_report_1961':[{'D6b'},{'D6c'}],
    'recipient_gift':[{'D7'}],
    'both_102_descriptions':[{'E1','E2'}],
    'Rome_volume_receipt':[]
}


def years(s):
    if s=='unknown':
        return None
    if '..' in s:
        a,b=map(int,s.split('..'))
        assert b>=a
        return set(range(a,b+1))
    def year(t):
        fields=list(map(int,t.split('-')))
        return date(*(fields+[1]*(3-len(fields)))).year
    return {year(t) for t in s.split('|')}


def confirms(dispatch,receipt):
    kind,item,year=dispatch
    other,target,when=receipt
    return (kind=='dispatch' and other=='receipt' and item==target=='volume' and
            year is not None and when is not None and max(year)<=min(when))


def transfer(inventory,exceptions,item):
    return item in inventory and item not in exceptions


def survive(records,blocked=(),modes=()):
    return {k for k,v in records.items() if not v[0].intersection(blocked) and v[1] not in modes}


def toys():
    s=('dispatch','volume',{7})
    assert confirms(s,('receipt','volume',{8}))
    for bad in (('receipt','sample',{9}),('catalogue','volume',{9}),('receipt','volume',None),
                ('receipt','volume',{6}),('inquiry','volume',{9}),('receipt','volume',{6,10})):
        assert not confirms(s,bad)
    assert not transfer({'volume','paper'},{'volume'},'volume')
    assert transfer({'volume','paper'},{'volume'},'paper')
    assert not survive({'entry':({'family'},'direct'),'copy':({'family','copy'},'indirect')},{'family'})
    assert not years('1600|1602')&years('1601') and years('1600..1602')&years('1601')


def check():
    R=list(csv.DictReader((BASE/'claims.tsv').read_text(encoding='utf-8').splitlines(),delimiter='\t'))
    assert len({r['id'] for r in R})==len(R) and all(all(r.values()) for r in R)
    records={r['id']:(set(r['dependencies'].split('+')),r['mode']) for r in R}
    Y={r['id']:years(r['when']) for r in R}
    assert Y['A1']==Y['A1b']=={1639}
    assert Y['A2']|Y['A3']==Y['A3b']=={1665,1666}
    earlier={y for y in Y['A3b'] if y<min(Y['A5'])}
    carrier={y-1 for y in Y['A6']}
    assert earlier=={1665} and carrier=={1666} and not earlier&carrier
    assert Y['A0']<={1639} and date.fromisoformat(R[2]['when'])<date.fromisoformat(R[0]['when'])
    assert all(max(Y[i])<min(Y[j]) for i,j in [('D2','D5'),('D5','D5b'),('D5b','D6b'),('D6b','D7')])
    assert Y['D6b']==Y['D6c'] and Y['D7']==Y['D7b'] and Y['E1']!=Y['D6b']
    assert not any(r['event']=='receipt' and r['object']=='volume' for r in R)
    assert {r['id'] for r in R if r['mode']=='institution' and r['object']=='volume'}=={'D7'}
    assert all(a<=records.keys() for branches in TESTS.values() for a in branches)
    scenarios=[('all',[],[]),('without_hearsay',[],['hearsay','recollection']),
               ('without_collections',[],['collection']),('without_both',[],['hearsay','recollection','collection']),
               ('without_dealer_billing',['Dealer','Tribune'],[]),('without_website_route',['Zandbergen','PressIndex'],[])]
    scenarios.extend(('drop_'+family,[family],[]) for family in sorted(set.union(*(v[0] for v in records.values()))))
    buf=io.StringIO()
    out=csv.writer(buf,lineterminator='\n')
    out.writerow(['scenario','retained_ids',*TESTS])
    for name,drop,modes in scenarios:
        ids=survive(records,drop,modes)
        out.writerow([name,' '.join(sorted(ids)),*(int(any(a<=ids for a in branches)) for branches in TESTS.values())])
    print(len(R),'claims',len(scenarios),'scenarios. Single-dispatch literal years incompatible.')
    return buf.getvalue()


if __name__=='__main__':
    if not __debug__:
        raise SystemExit('debug checks required')
    toys()
    data=check()
    target=BASE/'removal.csv'
    if sys.argv[1:]==['--save']:
        target.write_bytes(data.encode())
    else:
        assert target.read_text()==data
