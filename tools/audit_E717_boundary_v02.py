"""Independent source arithmetic and manuscript inventory replay; no compiler import."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter
from fractions import Fraction
from hashlib import sha256
import csv,gzip,json,math,re,sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings

ROOT=Path.cwd();OUT=Path('results/E717/v2');PAPER=Path('papers/boundary_prediction/v0.2')
def rational(value):return Fraction(int(value['numerator']),int(value['denominator']))
def select(value,keys):
    for key in keys:value=value[key]
    return value
def interpreted(expr):
    if 'source' in expr:
        path=expr['source']
        if expr['reader']=='json':data=load(path)
        elif expr['reader']=='csv':
            with open(path,encoding='utf8',newline='') as f:data=list(csv.DictReader(f))
        else:raise AssertionError('Reader outside specification')
        value=select(data,expr['selector']);cast=expr['cast']
        assert cast in (None,'int','float')
        return (int(value) if cast=='int' else float(value) if cast=='float' else value),{path}
    if 'const' in expr:assert set(expr)=={'const'};return expr['const'],set()
    args=[interpreted(x) for x in expr['args']];values=[x[0] for x in args];paths=set().union(*(x[1] for x in args))
    name=expr['op']
    if name=='rational':assert len(values)==1;value=rational(values[0])
    elif name=='div':
        assert len(values)==2
        if isinstance(values[0],(int,Fraction)) and isinstance(values[1],(int,Fraction)):value=Fraction(values[0])/Fraction(values[1])
        else:value=values[0]/values[1]
    elif name=='mul':assert len(values)==2;value=values[0]*values[1]
    elif name=='sub':assert len(values)==2;value=values[0]-values[1]
    elif name=='min':value=min(values)
    elif name=='max':value=max(values)
    elif name=='len':assert len(values)==1;value=len(values[0])
    else:raise AssertionError('Operator outside specification')
    return value,paths

def main():
    began=time.perf_counter();reg=load('data/metadata/E717_preregistration.json')
    for path in ('data/metadata/E717_preregistration.json','data/metadata/E717_code_freeze.json','data/metadata/E717_code_v2_freeze.json','data/metadata/E717_output_freeze.json','data/metadata/E717_audit_code_freeze.json'):verify_bindings(load(path)['bindings'])
    cells=load(OUT/'claims.json');old=load('results/E110/v1/cells.json');assert cells[:144]==old and len(old)==144
    by={c['id']:c for c in cells};assert len(by)==len(cells)==493
    for c in old:
        assert sha(c['source'])==c['sha256'];value=select(load(c['source']),c['selector'])
        if c['divide_selector']:value/=select(load(c['source']),c['divide_selector'])
        assert value==c['value'];assert c['display']==(str(int(value)) if c['id'].split(':')[-1].startswith('rank_') else format(value,'.6f'))
    for c in cells[144:]:
        value,paths=interpreted(c['expression']);assert paths==set(c['source_hashes'])
        assert all(sha(p)==reg['bindings'][p]==c['source_hashes'][p] for p in paths)
        assert c['value']==(float(value) if isinstance(value,Fraction) else value)
        assert c['exact_fraction']==(dict(numerator=str(value.numerator),denominator=str(value.denominator)) if isinstance(value,Fraction) else None)
        assert c['display']==(str(int(value)) if c['format']=='d' else format(float(value),c['format']))
    tables=load(OUT/'tables.json');oldtables=load('results/E110/v1/tables.json')
    assert all(tables[k]==v for k,v in oldtables.items());assert set(tables)=={'T'+str(n) for n in range(1,12)}
    md=(PAPER/'manuscript.md').read_text(encoding='utf8');expected_ids=set(c['id'] for c in old)
    def expect(tid,rows):
        actual=tables[tid];assert len(rows)==len(actual['rows'])
        for i,(label,values) in enumerate(rows):
            assert actual['rows'][i][0]==label and len(actual['rows'][i])==len(values)+1==len(actual['headers'])
            ids=[]
            for j,(key,value,fmt) in enumerate(values):
                cid=tid+':'+label+':'+key;assert cid not in expected_ids;expected_ids.add(cid);ids.append(cid)
                c=by[cid];assert c['format']==fmt
                assert float(value)==c['value']
                if isinstance(value,Fraction):assert rational(c['exact_fraction'])==value
                display=str(int(value)) if fmt=='d' else format(float(value),fmt)
                assert actual['rows'][i][j+1]==c['display']==display
            assert actual['claim_ids'][i]==ids
    configs=load('results/E712/v1/configurations.json');refs=load('results/E713/v1/summaries.json')
    names=[w+'|strict-v1|'+co+'|'+r for w in ('ZL','IT') for co in ('native','witness_matched') for r in ('EVA','STA')]
    assert [r['configuration'] for r in configs]==names
    assert {(r['configuration'],r['mode']) for r in refs}=={(n,m) for n in names for m in ('FREE','FIXED_EDGE')} and len(refs)==16
    def label(name):return ' / '.join(name.replace('|strict-v1','').split('|'))
    rows=[];fixed=[]
    for r in configs:
        n=r['boundaries'];o=Fraction(r['observed']);f=rational(r['free']['moments']['mean']);x=rational(r['fixed_edge']['moments']['mean'])
        fixed.append(100*(o-x)/n)
        vals=[(k,r[k],'d') for k in ('loci','tokens','boundaries')]
        vals += [('observed_pct',100*o/n,'.6f'),('free_pct',100*f/n,'.6f'),('fixed_pct',100*x/n,'.6f'),('free_excess_pp',100*(o-f)/n,'.6f'),('fixed_excess_pp',100*(o-x)/n,'.6f'),('free_upper',rational(r['free']['upper_reference_bound']),'.6f'),('fixed_upper',rational(r['fixed_edge']['upper_reference_bound']),'.6f')]
        rows.append((label(r['configuration']),vals))
    expect('T6',rows)
    rows=[]
    for r in refs:
        vals=[]
        for term in ('total','within_fixed_classes'):
            t=r['terms'][term];assert abs(t['observed']-t['reference_mean']-t['signed_excess'])<1e-14
            assert t['upper_count_with_conservative_ties']==0 and t['upper_rank_numerator']==1 and t['upper_rank_denominator']==1025
            vals.extend((term+'_'+key,t[key],'.6f') for key in ('observed','reference_mean','signed_excess'))
        vals.extend([('rank_n',r['terms']['total']['upper_rank_numerator'],'d'),('rank_d',r['terms']['total']['upper_rank_denominator'],'d')]);rows.append((label(r['configuration'])+' / '+r['mode'],vals))
    expect('T7',rows)
    rows=[]
    for w in ('ZL','IT'):
        with open('results/E010/v1/'+w+'_strict-v1/summary.csv',encoding='utf8',newline='') as f:oldcsv=list(csv.DictReader(f))
        for rep in ('EVA','STA'):
            r=next(c for c in oldcsv if c['model']=='observed' and c['representation']==rep and c['seed']=='0')
            a=next(c for c in refs if c['configuration']==w+'|strict-v1|native|'+rep and c['mode']=='FREE')
            b=next(c for c in refs if c['configuration']==a['configuration'] and c['mode']=='FIXED_EDGE')
            vals=[('observed',float(r['raw_mi_bits']),'.6f'),('column_mean',float(r['permutation_mean_bits']),'.6f'),('column_excess',float(r['corrected_mi_bits']),'.6f'),('word_mean',a['terms']['total']['reference_mean'],'.6f'),('word_excess',a['terms']['total']['signed_excess'],'.6f'),('fixed_mean',b['terms']['total']['reference_mean'],'.6f'),('fixed_excess',b['terms']['total']['signed_excess'],'.6f'),('column_draws',int(r['permutations']),'d'),('word_draws',a['replicates'],'d')]
            assert int(r['permutations'])==100 and a['replicates']==b['replicates']==1024
            rows.append((w+' / native / '+rep,vals))
    expect('T8',rows)
    terms=['total','coarse','mixed_x_to_D_given_C','mixed_C_to_y_given_D','within_fixed_classes','residual','chain_sum']
    examples=load('results/E709/v1/closed_form_examples.json');assert [x['name'] for x in examples[:3]]==['MIXED_C_TO_Y','MIXED_X_TO_D','PURE_WITHIN']
    expect('T9',[(r['name'],[(k,r['result'][k],'.6f') for k in terms]) for r in examples[:3]])
    op=load('results/E710/retention_validation.json')
    specs=[('Undeclared tokenizer fallback',op['cases_with_undeclared_fallback'],op['tokenizer_cases']),('Whole gate verdict differs',op['gate_whole_verdicts_differ'],op['gate_cases']),('MI component differs',op['component_differences']['MI'],op['gate_cases']),('Bilateral component differs',op['component_differences']['Bilat'],op['gate_cases'])]
    assert [(n,d) for _,n,d in specs]==[(504,512),(234,2400),(480,2400),(1200,2400)]
    expect('T10',[(l,[('numerator',n,'d'),('denominator',d,'d')]) for l,n,d in specs])
    rows=[]
    for r in configs:
        t=load(r['folder']+'/analysis.json')['boundary_information']['terms'];assert abs(t['total']-t['chain_sum'])<1e-12
        rows.append((label(r['configuration']),[(k,t[k],'.6f') for k in terms]))
    expect('T11',rows)
    narrative={}
    receipt_specs=[('chain_fixtures','E709','fixtures'),('chain_questions','E709','count_questions'),('word_orders','E709','all_word_permutations'),('isolated_functions','E710','selected_definitions'),('isolated_fixtures','E710','fixtures'),('moment_fixtures','E711','fixtures'),('moment_questions','E711','total_moment_questions'),('line_checks','E712','line_records_verified'),('word_projections','E712','word_projections_verified'),('source_origins','E712','distinct_source_origins'),('reference_draws','E713','replicates_replayed'),('boundary_events','E713','boundary_events_rebuilt')]
    for k,e,s in receipt_specs:narrative[k]=(load('results/'+e+'/retention_validation.json')[s],'d')
    narrative.update(configurations=(len(configs),'d'),reference_cells=(len(refs),'d'))
    for term,name in [('total','total_excess'),('within_fixed_classes','within_excess')]:
        values=[r['terms'][term]['signed_excess'] for r in refs]
        narrative[name+'_min']=(min(values),'.3f');narrative[name+'_max']=(max(values),'.3f')
    narrative['fixed_scalar_excess_min']=(min(fixed),'.2f');narrative['fixed_scalar_excess_max']=(max(fixed),'.2f')
    assert len(narrative)==20
    template=Path('experiments/E717_manuscript_template_v02_build_v2.md').read_text(encoding='utf8')
    for k,(value,fmt) in narrative.items():
        cid='N:'+k;expected_ids.add(cid);assert by[cid]['format']==fmt and by[cid]['value']==float(value)
        assert by[cid]['display']==(str(int(value)) if fmt=='d' else format(float(value),fmt))
        placeholder='{{'+cid+'}}';assert template.count(placeholder)==1;template=template.replace(placeholder,by[cid]['display'])
    assert set(by)==expected_ids
    for tid in ('T6','T7','T8','T9','T10','T11'):
        t=tables[tid];text='| '+' | '.join(t['headers'])+' |\n|'+'|'.join('---' for _ in t['headers'])+'|\n'+'\n'.join('| '+' | '.join(row)+' |' for row in t['rows'])
        assert template.count('{{'+tid+'}}')==1;template=template.replace('{{'+tid+'}}',text)
    assert template==(PAPER/'manuscript_build_v2.md').read_text(encoding='utf8')
    assert md==template.replace('inventory_and_information_v1.png','inventory_and_information_v2.png')
    for t in tables.values():
        for row in t['rows']:assert '| '+' | '.join(row)+' |' in md
    assert '{{' not in md and sum(len(t['rows']) for t in tables.values())==73
    points=load(OUT/'figure_points.json');expected=[]
    for i,name in enumerate(names):
        for mode,offset in [('FREE',-.11),('FIXED_EDGE',.11)]:
            ids=['T6:'+label(name)+':'+('free_excess_pp' if mode=='FREE' else 'fixed_excess_pp'),'T7:'+label(name)+' / '+mode+':total_signed_excess']
            for panel,cid in enumerate(ids):expected.append(dict(panel=panel,configuration=name,mode=mode,x=i+offset,value=by[cid]['value'],claim_id=cid))
    assert points==expected and len(points)==32
    assert sha(PAPER/'distance_diagnostic.png')==sha('papers/boundary_prediction/v0.1/distance_diagnostic.png')
    joined=[];total=0
    with gzip.open('results/E030/v1/records.jsonl.gz','rt',encoding='utf8') as f:records=[json.loads(line) for line in f]
    for w in ('ZL','IT'):
        raw={r['locus_id']:r for r in records if r['view']==w+'|strict-v1'};assert all(r['split']=='train' for r in raw.values())
        with gzip.open('results/E010/v1/'+w+'_strict-v1/locus_edges.jsonl.gz','rt',encoding='utf8') as f:previous=[json.loads(line) for line in f]
        previous=[r for r in previous if r['model']=='observed'];assert len(previous)==len(raw)*2
        assert {(r['representation'],r['locus_id']) for r in previous}=={(rep,l) for rep in ('EVA','STA') for l in raw}
        for rep in ('EVA','STA'):
            pairs=Counter()
            for p in (x for x in previous if x['representation']==rep):
                r=raw[p['locus_id']];assert p['seed']==0 and p['folio_group']==r['folio_group']
                assert p['original_lengths']==list(map(len,r['tokens']))
                words=[list(t) for t in r['tokens']] if rep=='EVA' else r['units']
                left=[u[-1] for u in words[:-1]];right=[u[0] for u in words[1:]]
                assert p['left']==left and p['right']==right;pairs.update(zip(left,right));total+=1
            n=sum(pairs.values());lc=Counter();rc=Counter()
            for (a,b),v in pairs.items():lc[a]+=v;rc[b]+=v
            mi=math.fsum(v/n*math.log2(v*n/(lc[a]*rc[b])) for (a,b),v in pairs.items())
            reference=next(r for r in refs if r['configuration']==w+'|strict-v1|native|'+rep and r['mode']=='FREE')
            assert abs(mi-reference['terms']['total']['observed'])<1e-11
            j=next(r for r in load(OUT/'cohort_join.json') if r['witness']==w and r['representation']==rep)
            assert j['loci']==len(raw) and j['tokens']==sum(len(r['tokens']) for r in raw.values()) and j['boundaries']==n
            assert j['locus_id_sha256']==sha256(('\n'.join(sorted(raw))+'\n').encode()).hexdigest() and j['exact_group_lengths_and_endpoint_arrays']
            assert abs(j['raw_MI_difference'])<=1e-11;joined.append(dict(witness=w,representation=rep,rows=len(raw),boundaries=n,MI_recomputed=mi))
    assert total==4514
    for link in re.findall(r'\]\(([^)]+)\)',md):
        if '://' not in link:
            path=(PAPER/link).resolve();assert path.is_relative_to(ROOT) and (path.exists() or path==ROOT/OUT/'independent_audit.json')
    for marker in ['## Plain-language explanation','**Question.**','**Approach.**','**Findings.**','**Limits.**','**Next step.**','not independent','not a complete external replication','edition/CLI/license limits','not ready for novelty claims','no decipherment','source download, contact or publication']:
        assert marker in md,marker
    visual=load(OUT/'visual_review.json');assert visual['inspected'] and not visual['point_changes']
    for p,h in visual['paths'].items():assert sha(p)==h
    assert visual['final_figure']==(PAPER/'inventory_and_information_v2.png').as_posix()
    run=load(OUT/'run_receipt.json');assert run['all_complete'] and run['total_claims']==493 and run['source_join_records']==total and run['table_rows']==73
    assert time.perf_counter()-began<reg['phase_seconds']
    dump(OUT/'independent_audit.json',dict(all_complete=True,utc=datetime.now(timezone.utc).isoformat(),claims_replayed=493,inherited_exact_definitions=144,new_table_cells=329,new_narrative_claims=20,tables=11,table_rows=73,figure_points=32,source_line_joins=total,joined_populations=joined,original_figure_preserved=True,v1_failure_and_v2_visual_repair_preserved=True,no_new_fit_or_holdout=True,seconds=time.perf_counter()-began,limits='Independent selector/typed-arithmetic replay plus separately specified source values, population endpoint arrays and MI recomputation. Original scientific results remain conditional on their earlier audits. No formal proof of prose, scientific interpretation or visual judgment.'))
    print(load(OUT/'independent_audit.json'))

if __name__=='__main__':main()
