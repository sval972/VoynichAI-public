from pathlib import Path
import sys,time,itertools,gzip,json,math,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','output_freeze']:verify_bindings(load('data/metadata/E624_'+n+'.json')['bindings'])
start=time.monotonic();out=Path('results/E624/v1');summary=load(out/'summary.json');assert summary['processed']==13696 and summary['status']=='COMPLETE_EXECUTION'
def cuts(word,raw,L):
    result=set()
    for lens in itertools.product(range(1,L+1),repeat=len(word)):
        if sum(lens)!=len(raw):continue
        key={};owner={};pos=0;valid=True
        for u,n in zip(word,lens):
            code=raw[pos:pos+n];pos+=n
            if (u in key and key[u]!=code) or (code in owner and owner[code]!=u):valid=False;break
            key[u]=code;owner[code]=u
        if valid:result.add(tuple(sorted(key.items())))
    return result
patterns=load(out/'canonical_patterns.json')
for c in patterns:
    raw=''.join(chr(0xe000+i) for i in c['raw_pattern']);expected=cuts(c['word_pattern'],raw,c['L']);r=c['result'];assert r['enumeration_complete'];assert {tuple((u,v) for u,v in row) for row in r['bindings']}==expected
families={};count=0;pair_count=0;full_comparisons=0;capacity=0
for path in summary['batches']:
    with gzip.open(path,'rt',encoding='utf8') as f:
        for line in f:
            c=json.loads(line);s=c['spec'];r=c['result'];D=sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1));assert r['status']=='COMPLETE' and r['original_domain']==D
            if D<len(s['unit_inventory']):assert r['original_capacity_impossible'] and r['tables'] is None;capacity+=1;count+=1;continue
            assert not r['original_capacity_impossible'] and len(r['tables'])==len(s['observed_option_groups'])
            for g,t in zip(s['observed_option_groups'],r['tables']):
                assert t['status']=='COMPLETE';expected={}
                for ri,raw in enumerate(g):
                    for wi,w in enumerate(s['plaintext_words']):
                        for row in cuts(w,raw,s['max_codeword_length']):expected.setdefault(row,[]).append([ri,wi])
                        pair_count+=1
                actual={tuple((u,v) for u,v in x['bindings']):x['supports'] for x in t['rows']};assert len(actual)==len(t['rows']) and actual==expected
            if c['kind']=='E598_FULL_FAMILY':
                ident=(tuple(s['unit_inventory']),tuple(s['atom_alphabet']),s['max_codeword_length'])
                if ident not in families:
                    pool=[''.join(x) for n in range(1,s['max_codeword_length']+1) for x in itertools.product(s['atom_alphabet'],repeat=n)];families[ident]=[dict(zip(s['unit_inventory'],v)) for v in itertools.permutations(pool,len(s['unit_inventory']))]
                for k in families[ident]:
                    expected=all(any(''.join(k[u] for u in w) in g for w in s['plaintext_words']) for g in s['observed_option_groups'])
                    actual=all(any(all(k[u]==v for u,v in row['bindings']) for row in t['rows']) for t in r['tables']);assert actual==expected;full_comparisons+=1
            count+=1
    assert time.monotonic()-start<600
assert count==13696
dump(out/'independent_word_pattern_audit.json',dict(status='pass_exact_pattern_rows_and_full_key_families',P1=True,P2=True,P3=True,P4=True,P5=True,cases=count,sourcefree_models=8696,scale_cases=5000,canonical_patterns=len(patterns),literal_pairs=pair_count,full_key_comparisons=full_comparisons,capacity_impossible_cases=capacity,no_producer_or_E615_import=True,no_native_search=True,seconds=time.monotonic()-start));print(dict(status='AUDITED',cases=count,full_key_comparisons=full_comparisons))
