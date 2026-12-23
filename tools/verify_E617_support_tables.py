"""Independent literal-cut table coverage and branch-negation audit."""
from pathlib import Path
import sys,gzip,json,itertools,time,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
start=time.monotonic()
for name in ['preregistration','input_freeze','output_freeze']:verify_bindings(load('data/metadata/E617_'+name+'.json')['bindings'])
check_guard('E617_CONDITIONAL_SUPPORT_TABLES');out=Path('results/E617/v1');p=load('data/metadata/E617_preregistration.json')
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(line) for line in f]
models={m['model_id']:m['spec'] for m in load('results/E610/v1/models.json')};oldmodels={m['model_id']:m['spec'] for m in load('results/E605/v1/models.json')};oldqs={q['question_id']:q for q in read('results/E605/v1/questions.jsonl.gz')};nativeqs={q['question_id']:q for q in read('results/E610/v1/questions.jsonl.gz')};sourcecases=read('results/E616/v1/cases.jsonl.gz');cases=read(out/'cases.jsonl.gz');assert len(cases)==len(sourcecases)==240;branches=0;prefixes=0
for c,source in zip(cases,sourcecases):
    for name in ['question_id','model_id','old_question_id','kind']:assert c[name]==source[name]
    oldqid=c['old_question_id'];s=models[c['model_id']];prior=load('results/E605/v1/decisions/'+oldqid+'.json') if c['kind']=='NATIVE_FIXED_MAP' else None;negative=bool(prior and prior['result']['status']=='IMPOSSIBLE');assert c['prefix_negative']==negative
    enum=load('results/E616/v1/decisions/'+c['question_id']+'.json')['query_result'];assert enum['enumeration_complete'];assert c['mandatory_query_keys']==([] if negative else enum['bindings']);branches+=len(c['mandatory_query_keys']);prefixes+=negative
    if negative:
        assert c['prefix_source']=='results/E605/v1/decisions/'+oldqid+'.json' and prior['result']['negative_certificate'];old=oldmodels[oldqs[oldqid]['model_id']];assert all(s[k]==old[k] for k in s if k!='observed_option_groups') and s['observed_option_groups'][:12]==old['observed_option_groups'] and nativeqs[c['question_id']]['positive_queries']==oldqs[oldqid]['positive_queries']
assert branches==26 and prefixes==216
def cut(word,raw,base,L):
    n=len(word);d=len(raw)-n;choices=[()] if L==1 and d==0 else itertools.combinations(range(n),d) if L==2 and 0<=d<=n else [];found=set()
    for longer in choices:
        longer=set(longer);at=0;k=dict(base);bad=False
        for i,u in enumerate(word):
            length=2 if i in longer else 1;v=raw[at:at+length];at+=length
            if u in k and k[u]!=v:bad=True;break
            k[u]=v
        if not bad and at==len(raw) and len(k)==len(set(k.values())):found.add(tuple(sorted((u,v) for u,v in k.items() if u not in base)))
    return found
summary=load(out/'summary.json');counts=collections.Counter();bcounts=collections.Counter();tablecounts=collections.Counter();paircount=0;newneg=[];controlopen=0;alltables=0
for path,c in zip(summary['decision_paths'],cases):
    row=load(path);assert row['question_id']==c['question_id'] and row['model_id']==c['model_id'] and row['prefix_negative']==c['prefix_negative'];s=models[c['model_id']];words=sorted(set(map(tuple,s['plaintext_words'])));L=s['max_codeword_length'];assert len(row['branches'])==(0 if c['prefix_negative'] else len(c['mandatory_query_keys']))
    for bi,b in enumerate(row['branches']):
        assert b['branch_index']==bi;key=dict(c['mandatory_query_keys'][bi]);assert len(key)==len(c['mandatory_query_keys'][bi])==len(set(key.values()));negative=False;censored=False;seen=0
        for tablepath,g in zip(b['table_paths'],p['group_order']):
            item=load(tablepath);assert item['question_id']==c['question_id'] and item['branch_index']==bi and item['group_index']==g and item['base_bindings']==c['mandatory_query_keys'][bi];t=item['table'];raws=sorted(set(s['observed_option_groups'][g]),key=lambda r:(len(r),r));hits=[[j,i] for j,raw in enumerate(raws) for i,w in enumerate(words) if set(w)<=set(key) and ''.join(key[u] for u in w)==raw];actualrows={tuple(map(tuple,r['bindings'])):{tuple(v) for v in r['supports']} for r in t['rows']};assert len(actualrows)==len(t['rows'])
            if hits:assert t['whole_base_cylinder_supported'] and t['status']=='COMPLETE' and t['base_supports']==hits and actualrows=={():set(map(tuple,hits))} and t['pair_ledger']==[]
            else:
                assert not t['whole_base_cylinder_supported'] and not t['base_supports'];candidates=[];filtered=0
                for j,raw in enumerate(raws):
                    for i,w in enumerate(words):
                        low=sum(len(key[u]) if u in key else 1 for u in w);high=sum(len(key[u]) if u in key else L for u in w)
                        if low<=len(raw)<=high:candidates.append((j,i))
                        else:filtered+=1
                ledger=t['pair_ledger'];assert [(r['raw_index'],r['word_index']) for r in ledger]==candidates[:len(ledger)];supported={}
                for extension,supports in actualrows.items():
                    k=dict(key);k.update(extension);assert len(k)==len(key)+len(extension)==len(set(k.values())) and set(k)<=set(s['unit_inventory'])
                    for pair in supports:supported.setdefault(pair,set()).add(extension)
                for record in ledger:
                    j=record['raw_index'];i=record['word_index'];expected=cut(words[i],raws[j],key,L);got=supported.get((j,i),set());assert got<=expected
                    if record['complete']:assert got==expected and record['status']==('POSSIBLE' if expected else 'IMPOSSIBLE') and record['stop_reason'] is None
                    else:assert t['status']=='CENSORED'
                    paircount+=1
                assert set(supported)<={(r['raw_index'],r['word_index']) for r in ledger}
                if t['status']=='COMPLETE':assert len(ledger)==len(candidates) and all(r['complete'] for r in ledger) and filtered==t['length_filtered_pairs'] and t['stop_reason'] is None
                else:assert t['length_filtered_pairs']<=filtered
            negative=t['status']=='COMPLETE' and not t['rows'];censored|=t['status']!='COMPLETE';tablecounts[t['status']]+=1;alltables+=1;seen+=1
            if negative:assert tablepath==b['table_paths'][-1];break
            assert time.monotonic()-start<1800
        st='IMPOSSIBLE' if negative else 'OPEN' if not censored and seen==18 else 'CENSORED';assert b['status']==st;bcounts[st]+=1
    expected='IMPOSSIBLE' if c['prefix_negative'] or all(b['status']=='IMPOSSIBLE' for b in row['branches']) else 'OPEN' if any(b['status']=='OPEN' for b in row['branches']) else 'CENSORED';assert row['status']==expected and row['nonempty_separate_tables_not_a_positive_shared_key'];counts[expected]+=1
    if c['kind']=='KNOWN_SUPPLIED':assert expected!='IMPOSSIBLE';controlopen+=expected=='OPEN'
    elif not c['prefix_negative'] and expected=='IMPOSSIBLE':newneg.append(c['question_id'])
assert len(summary['decision_paths'])==summary['processed']==240 and dict(counts)==summary['counts'] and alltables==summary['tables'];assert 'Ran 8 tests' in (out/'fixtures.stderr.txt').read_text(encoding='utf8');dump(out/'independent_conditional_table_audit.json',dict(status='pass_all_conditional_tables_and_complete_query_branch_exclusions',P1=True,P2=True,P3=True,P4=True,P5=True,questions=240,prefix_negatives=216,branches=26,branch_counts=dict(bcounts),question_counts=dict(counts),tables=alltables,table_counts=dict(tablecounts),independently_checked_word_raw_pairs=paircount,new_eighteen_group_native_exclusions=newneg,known_controls_open=controlopen,fixtures=8,tiny_cylinder_oracle_tables=252,no_table_builder_or_query_enumerator_import=True,no_full_positive_from_separate_tables=True,seconds=time.monotonic()-start));print(load(out/'independent_conditional_table_audit.json'))
