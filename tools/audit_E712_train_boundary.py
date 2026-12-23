"""Independent raw-record reconstruction; never imports E712 production adapter."""
from pathlib import Path
from fractions import Fraction
from collections import Counter, defaultdict
from functools import lru_cache
import gzip, json, sys, time, unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load, dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E711_ordered_event_oracle import event_moments
from tools.E709_entropy_oracle import decompose_by_entropy
from src.corpus.atomic_units import UnitMap

def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(s) for s in f]
def q(value):return dict(numerator=str(Fraction(value).numerator),denominator=str(Fraction(value).denominator))
def enc(record):return {k:q(v) for k,v in record.items()}
@lru_cache(None)
def moments(counts,endpoints):return event_moments(counts,endpoints)
def aggregate(rows):
    observed=sum(r['observed'] for r in rows); n=sum(r['boundaries'] for r in rows)
    answer=dict(loci=len(rows),tokens=sum(r['tokens'] for r in rows),boundaries=n,
        observed=observed,observed_rate=observed/n if n else None)
    for name in ('free','fixed_edge'):
        ms=[r[name] for r in rows]; mu=sum((m['mean'] for m in ms),Fraction()); var=sum((m['variance'] for m in ms),Fraction())
        d=Fraction(observed)-mu
        upper=Fraction(1) if d<=0 else var/(var+d*d)
        lower=Fraction(1) if d>=0 else var/(var+d*d)
        answer[name]=dict(moments=enc(dict(mean=mu,variance=var,second_moment=var+mu*mu)),
            reference_rate=float(mu/n) if n else None,signed_excess=q(d),
            upper_reference_bound=q(upper),lower_reference_bound=q(lower),
            zero_variance_lines=sum(m['variance']==0 for m in ms))
    return answer

def main():
    start=time.perf_counter(); p=load('data/metadata/E712_preregistration.json')
    for file in ['data/metadata/E712_preregistration.json','data/metadata/E712_code_freeze.json',
                 'data/metadata/E712_output_freeze.json','data/metadata/E712_audit_code_freeze.json']:
        verify_bindings(load(file)['bindings'])
    source=read('results/E030/v1/records.jsonl.gz'); members=load('results/E030/v1/memberships.json')
    split=load('data/metadata/folio_split.json'); out=Path('results/E712/v1')
    configs=load(out/'configurations.json'); assert len(configs)==8
    receipt=load(out/'run_receipt.json'); assert receipt['fixtures']>=12 and receipt['all_requested_completed']
    seen=set(); line_total=0; max_error=0; verified_tokens=0; all_origins=set()
    expected_members={}
    for view in p['views']:
        subset={r['locus_id']:(i,r) for i,r in enumerate(source) if r['view']==view}
        assert len(subset)==sum(r['view']==view for r in source)
        table=UnitMap.read(Path('data/raw/E008_sources')/('STA-Eva_def.bit' if view.startswith('ZL') else 'STA-EvaT_def.bit'))
        for cohort in p['cohorts']:
            key=view+'|'+cohort; ids=members[key]; assert len(ids)==len(set(ids))
            assert set(ids)<=set(subset)
            if cohort=='native': assert set(ids)==set(subset)
            expected_members[key]=ids
            for rep in p['representations']:
                config=key+'|'+rep; seen.add(config)
                configrow=next(c for c in configs if c['configuration']==config)
                folder=out/config.replace('|','_'); assert folder.as_posix()==configrow['folder']
                result=load(folder/'analysis.json'); saved=read(folder/'lines.jsonl.gz')
                raw=[]; initials=Counter(); finals=Counter(); alphabet=set()
                for locus in sorted(ids):
                    index,r=subset[locus]
                    assert r['split']=='train' and split[r['folio_group']]['split']=='train'
                    assert r['page'] in split[r['folio_group']]['pages']
                    assert len(r['tokens'])==len(r['units'])==len(r['spans']) and len(r['tokens'])>=3
                    for token,unit,spans in zip(r['tokens'],r['units'],r['spans']):
                        assert table.decode(unit)==token and table.encode(token)==(unit,spans)
                    words=[tuple(token) for token in r['tokens']] if rep=='EVA' else [tuple(u) for u in r['units']]
                    raw.append((index,r,words)); verified_tokens+=len(words); all_origins.add((view,index))
                    for w in words: initials[w[0]]+=1; finals[w[-1]]+=1; alphabet.update(w)
                preference=[]; cls={}
                for u in sorted(alphabet):
                    cls[u]=1 if initials[u]>2*finals[u] else 2 if finals[u]>2*initials[u] else 0
                    preference.append(dict(unit=u,initial=initials[u],final=finals[u],classification=cls[u]))
                assert result['preferences']==preference
                expected=[]; edges=Counter(); groups=defaultdict(list)
                assert len(saved)==len(raw)
                for (index,r,words),s in zip(raw,saved):
                    flags=[(int(cls[w[-1]]==2),int(cls[w[0]]==1)) for w in words]
                    cats=[2*a+b for a,b in flags]; counts=tuple(cats.count(k) for k in range(4))
                    score=sum(flags[j][0]*flags[j+1][1] for j in range(len(words)-1))
                    interior=tuple(cats[1:-1].count(k) for k in range(4))
                    ms=dict(free=moments(counts,None),fixed_edge=moments(interior,(flags[0][0],flags[-1][1])))
                    row=dict(source_record_index=index,locus_id=r['locus_id'],folio_group=r['folio_group'],page=r['page'],
                             categories=cats,category_counts=list(counts),tokens=len(words),boundaries=len(words)-1,observed=score,
                             free=enc(ms['free']),fixed_edge=enc(ms['fixed_edge']))
                    assert row==s,config+' '+r['locus_id']
                    for m in ms.values():
                        assert m['variance']>=0
                        if not m['variance']: assert m['mean']==score
                    row.update(ms); expected.append(row); groups[r['folio_group']].append(row)
                    for j in range(len(words)-1): edges[(words[j][-1],words[j+1][0])]+=1
                summary=aggregate(expected); assert result['summary']==summary
                assert configrow==dict(configuration=config,folder=folder.as_posix(),**summary)
                assert result['folios']==[dict(folio_group=g,**aggregate(rows)) for g,rows in sorted(groups.items())]
                ends=sorted({a for a,b in edges}); starts=sorted({b for a,b in edges})
                matrix=[[edges[a,b] for b in starts] for a in ends]
                info=result['boundary_information']; assert info['final_units']==ends and info['initial_units']==starts and info['counts']==matrix
                terms=decompose_by_entropy(matrix,[cls[u] for u in ends],[cls[u] for u in starts])
                for k,v in terms.items():
                    error=abs(v-info['terms'][k]); max_error=max(max_error,error)
                    assert error<=p['information_tolerance'],(config,k,error)
                assert abs(info['terms']['total']-info['terms']['chain_sum'])<=p['information_tolerance']
                line_total+=len(saved)
                assert time.perf_counter()-start < p['phase_seconds']
    assert len(seen)==8 and seen=={r['configuration'] for r in configs}
    exposure=load(out/'exposure_log.json'); assert exposure['admitted_memberships']==expected_members
    assert not exposure['validation_text_opened'] and not exposure['final_test_text_opened']
    assert expected_members['ZL|strict-v1|witness_matched']==expected_members['IT|strict-v1|witness_matched']
    dump(out/'independent_audit.json',dict(all_complete=True,fixtures=receipt['fixtures'],configurations=len(seen),
        line_records_verified=line_total,word_projections_verified=verified_tokens,
        distinct_source_origins=len(all_origins),unique_independent_moment_questions=moments.cache_info().currsize,
        exact_rational_comparisons=True,max_information_error=max_error,
        no_protected_text_opened=True,seconds=time.perf_counter()-start,
        no_meaning_language_or_key_claim=True))
    print(load(out/'independent_audit.json'))

if __name__=='__main__':main()
