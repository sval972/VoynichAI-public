from pathlib import Path
from dataclasses import asdict
import sys,itertools,time,re
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.atomic_units import UnitMap
verify_bindings(load('data/metadata/E413_audit_freeze_v1.json')['bindings']);reg=load('data/metadata/E413_preregistration.json');verify_bindings(reg['bindings']);R=Path('results/E413/v1');start=time.perf_counter()
def forward(word,rules,finite=False):
    if finite:
        return sorted(tuple(z['code'] for z in p) for n in range(1,len(word)+1) for p in itertools.product(rules,repeat=n) if ''.join(z['spelling'] for z in p)==word)
    states=[('',())];found=[]
    while states:
        rendered,codes=states.pop()
        for rule in rules:
            text=rendered+rule['spelling'];path=codes+(rule['code'],)
            if text==word:found.append(path)
            elif word.startswith(text):states.append((text,path))
    return sorted(found)
def check(saved,rules,finite=False):
    word=saved['word'];oracle=forward(word,rules,finite);codes={z['code']:z for z in rules};paths=[]
    for path in saved['paths']:
        cursor=0;seq=[]
        for edge in path:
            rule=codes[edge['code']];end=cursor+len(rule['spelling']);assert edge==dict(start=cursor,end=end,**rule) and word[cursor:end]==rule['spelling'];cursor=end;seq.append(rule['code'])
        assert cursor==len(word);paths.append(tuple(seq))
    assert saved['code_sequences']==[list(p) for p in paths] and len(paths)==saved['paths_retained'] and len(set(paths))==len(paths) and set(paths)<=set(oracle)
    expected=[]
    for i in saved['nodes']:
        for rule in sorted(rules,key=lambda r:(r['source_line'],r['code'],r['spelling'])):
            if word[i:].startswith(rule['spelling']):expected.append(dict(start=i,end=i+len(rule['spelling']),**rule))
    assert saved['nodes']==list(range(len(saved['nodes']))) and saved['edges']==expected and saved['intrinsic_unit_truth']=='UNKNOWN'
    if saved['graph_complete']:assert len(saved['nodes'])==len(word)+1 and saved['exact_total_paths']==len(oracle)
    else:assert len(saved['nodes'])<len(word)+1 and saved['exact_total_paths'] is None
    if saved['status']=='COMPLETE':assert saved['graph_complete'] and sorted(paths)==oracle and saved['paths_complete'] and saved['no_parse_certified']==(len(oracle)==0) and saved['unique_route_certified']==(len(oracle)==1)
    else:assert saved['status']=='CENSORED' and not saved['paths_complete'] and not saved['no_parse_certified'] and not saved['unique_route_certified']
    return len(paths)
cases=readgz(R/'finite_cases.jsonl.gz');assert len(cases)==1890;expected_words=[''.join(p) for n in range(1,5) for p in itertools.product('01',repeat=n)];spellings=['0','1','00','01','10','11'];total=0
for i,case in enumerate(cases):
    mask=i//30+1;rules=[dict(code='ID'+str(k),spelling=w,source_line=k+1) for k,w in enumerate(spellings) if mask>>k&1];assert case['case_id']==i and case['mask']==mask and case['rules']==rules and case['result']['word']==expected_words[i%30] and case['result']['status']=='COMPLETE';total+=check(case['result'],rules,True)
caps=load(R/'cap_controls.json');assert len(caps)==10
for i,cap in enumerate(caps):
    assert cap['cap']==i//2+1 and cap['kind']==('paths' if i%2==0 else 'graph') and cap['result']['status']=='CENSORED';check(cap['result'],cap['rules'],True)
sources=load(R/'source_relations.json');assert len(sources)==2;native=0;rows=[]
for path,saved in zip(reg['sources'],sources):
    mapper=UnitMap.read(path);raw=Path(path).read_text('utf-8-sig').splitlines();allrules=[dict(code=line.split()[0],spelling=line.split()[1],source_line=n) for n,line in enumerate(raw[4:],5) if line.strip()];rules=[z for z in allrules if re.fullmatch('[a-z]+',z['spelling'])];excluded=[z for z in allrules if z not in rules]
    assert saved['source']==path and saved['all_rules']==allrules and saved['scoped_rules']==rules==[asdict(z) for z in mapper.rules] and saved['excluded_rules']==excluded and saved['prefix_pairs']==[dict(short=a,long=b) for a in rules for b in rules if a['code']!=b['code'] and b['spelling'].startswith(a['spelling'])]
    words=sorted({z['spelling'] for z in rules}|set(reg['queries']),key=lambda w:(len(w),w));assert [z['word'] for z in saved['graphs']]==words
    for graph in saved['graphs']:
        assert graph['result']['status']=='COMPLETE';check(graph['result'],rules);word=graph['word'];units,spans=mapper.encode(word);assert units==graph['canonical_codes'] and spans==graph['canonical_spans'] and graph['canonical_roundtrip']==word==mapper.decode(units) and units in graph['result']['code_sequences'] and graph['native_query']==(word in reg['queries']);native+=graph['native_query']
        # Independent occupancy implementation of the documented global priority convention.
        occupied=[False]*len(word);segments=[]
        for rule in sorted(rules,key=lambda r:-len(r['spelling'])):
            for offset in range(len(word)-len(rule['spelling'])+1):
                end=offset+len(rule['spelling'])
                if word[offset:end]==rule['spelling'] and not any(occupied[offset:end]):occupied[offset:end]=[True]*(end-offset);segments.append(dict(start=offset,end=end,code=rule['code'],rule_line=rule['source_line']))
        assert all(occupied) and sorted(segments,key=lambda z:z['start'])==spans
    collision=next((z for z in saved['graphs'] if z['result']['exact_total_paths']>1),None);assert collision==saved['first_shortest_collision'] and collision is not None and saved['general_unique_decodability']=='FALSE_COLLISION_PROVED'
    for w in ['in','iin']:assert next(z for z in saved['graphs'] if z['word']==w)['result']['exact_total_paths']>1
    rows.append(dict(source=path,scoped_rules=len(rules),excluded_rules=len(excluded),prefix_pairs=len(saved['prefix_pairs']),first_collision=collision['word'],native_routes=[dict(word=z['word'],paths=z['result']['exact_total_paths'],canonical=z['canonical_codes']) for z in saved['graphs'] if z['native_query']]))
assert native==12 and time.perf_counter()-start<=180;dump(R/'independent_validation.json',dict(status='pass',finite_full_set_cases=1890,finite_paths=total,capped_controls=10,native_canonical_roundtrips=12,source_table_scopes_and_lines_exact=True,independent_canonical_priority_occupancy_checks=True,source_summary=rows,predictions={k:'PASS' for k in ['U1','U2','U3','U4','U5']},no_new_native_or_protected_values=True,seconds=time.perf_counter()-start));print(load(R/'independent_validation.json'))
