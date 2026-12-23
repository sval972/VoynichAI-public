"""Independent flat emission index/backward recurrence; no producer imports."""
from pathlib import Path
from datetime import datetime,timezone
from collections import defaultdict,Counter
from functools import lru_cache
import sys,json,hashlib
sys.path.insert(0,str(Path.cwd()));sys.setrecursionlimit(20000)
from tools.run_positional_inventory import load,dump,readgz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','vocabulary_freeze','output_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E734_'+n+'.json')['bindings'])
original=readgz('results/E732/v1/block_consistency.jsonl.gz');old={(r['case'],r['block_ordinal']):r for r in original};ready=[r for r in original if r['disposition']=='READY']
vocab=readgz('results/E734/v1/vocabulary_oracles.jsonl.gz');assert len(vocab)==527
origins=defaultdict(list);local_words={}
for r in ready:
    i=0
    for p in r['input_conversions']:
        for j,t in enumerate(p['conversion']['parts']):
            word=''.join(t['units']);assert r['words'][i]==word
            origins[word].append(dict(case=r['case'],block_ordinal=r['block_ordinal'],group_id=r['group_id'],quality_stratum=r['quality_stratum'],source_layer_stratum=r['source_layer_stratum'],pair_id=p['pair_id'],child_analysis_id=p['child_analysis_ids'][j],child_source_line_ordinal=p['child_source_line_ordinals'][j],unit_word_index=i,original_IAST=t['original'],role='PRIOR_TRAIN'));i+=1
    local_words[r['case'],r['block_ordinal']]=tuple(sorted(set(r['words'])))
global_words=tuple(sorted(origins));assert len(global_words)==2257
assert vocab[0]==dict(scope='EXPOSED_TRAIN_TYPES_ORACLE',words=list(global_words),origins={w:origins[w] for w in global_words},transductive_oracle_not_independent_lexicon=True)
assert vocab[1:]==[dict(scope='LOCAL_TYPES_ORACLE',case=r['case'],block_ordinal=r['block_ordinal'],words=list(local_words[r['case'],r['block_ordinal']]),order_and_counts_not_supplied_to_decoder=True) for r in ready]
rr=sorted([dict(id='ID',u='',v='',w='')]+load('results/E732/v1/compiled_inventory.json')['rules'],key=lambda r:r['id']);lookup={r['id']:r for r in rr}

@lru_cache(maxsize=8)
def compile_flat(words):
    possible=sorted({''}|{r['v'] for r in rr});prefixes=[p for p in possible if any(w[:len(p)]==p for w in words)];flat={p:defaultdict(list) for p in prefixes};h=hashlib.sha256();records=0
    for p in prefixes:
        for word in words:
            for r in rr:
                n=len(word)-len(p)-len(r['u'])
                if n<0:continue
                middle=word[len(p):len(p)+n]
                if word!=p+middle+r['u'] or r['v'] not in flat:continue
                emitted=middle+r['w'];record=dict(incoming_prefix=p,word=word,rule_id=r['id'],emission=emitted,outgoing_prefix=r['v'])
                flat[p][emitted].append(record);records+=1;h.update((json.dumps(record,ensure_ascii=True,sort_keys=True,separators=(',',':'))+'\n').encode())
    nodes=sum(1+len({e[:j] for e in ems for j in range(1,len(e)+1)}) for ems in flat.values())
    receipt=dict(status='COMPLETE',words=len(words),incoming_prefixes=len(prefixes),transition_records=records,trie_nodes=nodes,transition_sha256=h.hexdigest(),word_list_sha256=hashlib.sha256(json.dumps(words,ensure_ascii=True,separators=(',',':')).encode()).hexdigest(),ordering='EMISSION_LENGTH_THEN_WORD_STRING_THEN_RULE_ID')
    lengths={p:sorted({len(e) for e in ems}) for p,ems in flat.items()}
    return flat,lengths,receipt

def match_records(flat,lengths,target,pos,prefix):
    for width in lengths.get(prefix,[]):
        if width<=len(target)-pos:yield from flat[prefix].get(target[pos:pos+width],[])

def validate_witness(witness,words,target):
    pending='';pos=0;emitted=[];spans=[];assert len(witness['words'])==len(witness['rule_ids'])==len(witness['emissions'])
    for word,rid,piece in zip(witness['words'],witness['rule_ids'],witness['emissions']):
        assert word in words;r=lookup[rid];n=len(word)-len(pending)-len(r['u']);assert n>=0;middle=word[len(pending):len(pending)+n]
        assert word==pending+middle+r['u'] and piece==middle+r['w'];spans.append([pos,pos+len(piece)]);pos+=len(piece);emitted.append(piece);pending=r['v']
    assert not pending and ''.join(emitted)==target==witness['output'] and spans==witness['unit_spans'] and 0<len(emitted)<=2*len(target)+2

def independent_query(words,target):
    flat,lengths,_=compile_flat(words);edge_count=0
    @lru_cache(None)
    def back(pos,prefix):
        nonlocal edge_count
        total=0
        for r in match_records(flat,lengths,target,pos,prefix):
            edge_count+=1;end=pos+len(r['emission']);p=r['outgoing_prefix']
            if end==len(target) and not p:total+=1
            else:
                assert (end,int(not p))>(pos,int(not prefix));total+=back(end,p)
        return total
    total=back(0,'');witness=None
    if total:
        pos=0;prefix='';ww=[];ids=[];pieces=[];spans=[]
        while True:
            choices=[]
            for r in match_records(flat,lengths,target,pos,prefix):
                end=pos+len(r['emission']);p=r['outgoing_prefix'];terminal=end==len(target) and not p
                if terminal or back(end,p)>0:choices.append((r,end,p,terminal))
            r,end,p,terminal=choices[0];ww.append(r['word']);ids.append(r['rule_id']);pieces.append(r['emission']);spans.append([pos,end]);pos=end;prefix=p
            if terminal:break
        witness=dict(words=ww,rule_ids=ids,emissions=pieces,unit_spans=spans,output=''.join(pieces))
    return total,back.cache_info().currsize,edge_count,witness

def fixed_count(words,target):
    @lru_cache(None)
    def f(j,prefix,pos):
        if j==len(words):return int(not prefix and pos==len(target))
        z=words[j];total=0
        for r in rr:
            n=len(z)-len(prefix)-len(r['u'])
            if n<0:continue
            middle=z[len(prefix):len(prefix)+n];emitted=middle+r['w']
            if z==prefix+middle+r['u'] and target.startswith(emitted,pos):total+=f(j+1,r['v'],pos+len(emitted))
        return total
    return f(0,'',0)

receipts=load('results/E734/v1/compiler_receipts.json');assert len(receipts)==527
assert receipts[0]==dict(scope='EXPOSED_TRAIN_TYPES_ORACLE',case=None,block_ordinal=None,**compile_flat(global_words)[2])
for rec,r in zip(receipts[1:],ready):assert rec==dict(scope='LOCAL_TYPES_ORACLE',case=r['case'],block_ordinal=r['block_ordinal'],**compile_flat(local_words[r['case'],r['block_ordinal']])[2])
rows=readgz('results/E734/v1/inverse_queries.jsonl.gz');journal=[json.loads(s) for s in Path('results/E734/v1/query_journal.jsonl').read_text(encoding='utf8').splitlines()];assert rows==journal and len(rows)==2112
expected=[]
for r in original:
    key=r['case'],r['block_ordinal']
    if r['disposition']!='READY':expected.append((key,None,None))
    else:expected.extend((key,scope,kind) for scope in ['LOCAL_TYPES_ORACLE','EXPOSED_TRAIN_TYPES_ORACLE'] for kind in ['ACTUAL','FROZEN_NEGATIVE'])
assert [((q['case'],q['block_ordinal']),q.get('scope'),q.get('target_kind')) for q in rows]==expected
checked=0;primary_witnesses=0;alternative_witnesses=0;counts_by_scope=defaultdict(Counter);strata=defaultdict(lambda:defaultdict(Counter));monotone={};max_count=0
for q in rows:
    r=old[q['case'],q['block_ordinal']]
    for k in ['group_id','quality_stratum','source_layer_stratum']:assert q[k]==r[k]
    if q.get('scope') is None:assert q['status']=='NOT_RUN_OLD_DISPOSITION' and q['old_disposition']==r['disposition'];continue
    scope=q['scope'];kind=q['target_kind'];words=local_words[r['case'],r['block_ordinal']] if scope=='LOCAL_TYPES_ORACLE' else global_words
    target=r['target'] if kind=='ACTUAL' else r['negative_definition']['target'];reference=int(r['actual']['count'] if kind=='ACTUAL' else r['negative']['count'])
    assert q['target']==target and int(q['old_provider_sequence_count'])==reference and q['old_E731_disposition']==r['old_E731_disposition']
    total,states,edges,witness=independent_query(words,target);a=q['result'];assert q['status']==a['status']=='EXACT' and int(a['count'])==total and a['states']==states and a['edges']==edges and a['witness']==witness
    assert a['analysis_count_unit']=='LABELLED_LEXICAL_RULE_ANALYSES' and a['censor'] is None and total>=reference and states<=10000 and edges<=100000
    comp=dict(reference_count=str(reference),inverse_count=str(total),alternative_derivation_count=str(total-reference),provider_unit_sequence_unique_relative_to_oracle=bool(reference and total==reference),alternative_unit_sequence_exists=total>reference);assert q['provider_comparison']==comp
    assert q['first_witness_equals_provider']==(witness['words']==r['words'] if total else None)
    if witness:validate_witness(witness,words,target);primary_witnesses+=1
    if kind=='ACTUAL':
        d=q['provider_diagnostic'];m=fixed_count(tuple(r['words']),target);assert m==reference and d['status']=='EXACT' and d['provider_count']==str(m) and d['alternative_count']==str(total-m)
        if total>m:validate_witness(d['alternative_witness'],words,target);assert d['alternative_witness']['words']!=r['words'];alternative_witnesses+=1
        else:assert d['alternative_witness'] is None
    else:assert q['provider_diagnostic'] is None
    mkey=r['case'],r['block_ordinal'],kind
    if scope=='LOCAL_TYPES_ORACLE':monotone[mkey]=total
    else:assert total>=monotone[mkey]
    c=counts_by_scope[scope];tag=r['quality_stratum']+'|'+r['source_layer_stratum']+'|'+kind;st=strata[scope][tag]
    c[kind+'_EXACT']+=1;st['EXACT']+=1;c[kind+'_positive']+=total>0;st['positive']+=total>0
    if kind=='ACTUAL':
        c['previously_compatible']+=reference>0;c['previously_compatible_with_alternative_sequence']+=bool(reference and total>reference);c['previously_incompatible_now_positive']+=bool(not reference and total);c['provider_sequence_unique_relative_to_oracle']+=bool(reference and total==reference);c['first_witness_equals_provider']+=q['first_witness_equals_provider'] is True;c['provider_diagnostic_EXACT']+=1
    checked+=1;max_count=max(max_count,total)
summary=load('results/E734/v1/summary.json');assert summary['inverse_queries']==checked==2104 and summary['global_word_types']==2257 and load('results/E734/v1/scientific_tests.json')['all_complete']
for scope,c in counts_by_scope.items():assert summary['scopes'][scope]==dict(counts=dict(c),strata={k:dict(v) for k,v in strata[scope].items()})
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P0='PASS',inverse_queries=checked,compiler_receipts=527,primary_witnesses_checked=primary_witnesses,alternative_witnesses_checked=alternative_witnesses,largest_labelled_analysis_count=str(max_count),global_word_types=2257,all_vocabulary_origins_replayed=True,all_local_global_monotonicity_checks_pass=True,censored_queries=0,censored_provider_diagnostics=0,producer_helpers_imported=False,method='Independent flat emission dictionary/backward memoisation, literal source-rule fixed-sequence comparison, vocabulary-origin replay',limits='Known units and transductive vocabulary oracles; counts are labelled analyses, not distinct meanings or verified translations.')
p=Path('results/E734/v1/independent_audit.json');assert not p.exists();dump(p,out);print(out)
