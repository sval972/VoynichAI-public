from pathlib import Path
import sys,gzip,json,time,collections,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from src.statistics.finite_support_table_decision import decide_tables
for n in ['preregistration','input_freeze']:verify_bindings(load('data/metadata/E619_'+n+'.json')['bindings'])
check_guard('E619_NATIVE_TABLE_PREPARATION');p=load('data/metadata/E619_preregistration.json');out=Path('results/E619/v1');(out/'decisions').mkdir(exist_ok=False);(out/'branches').mkdir();models={m['model_id']:m['spec'] for m in load('results/E610/v1/models.json')}
with gzip.open('results/E610/v1/questions.jsonl.gz','rt',encoding='utf8') as f:questions={q['question_id']:q for q in (json.loads(x) for x in f)}
def certificate(w,s,qs):
    k=dict(w['bindings']);words=sorted(set(map(tuple,s['plaintext_words'])));enc={}
    for i,word in enumerate(words):
        if set(word)<=set(k):enc.setdefault(''.join(k[u] for u in word),[]).append(i)
    certain=[[[j,i] for j,raw in enumerate(sorted(set(g),key=lambda r:(len(r),r))) for i in enc.get(raw,[])] for g in s['observed_option_groups']];assert all(certain) and all(set(word)<=set(k) and ''.join(k[u] for u in word)==raw for word,raw in qs);return dict(w,certain_option_lexical_witness_indices=certain,no_global_UD_assumption=True)
start=time.monotonic();paths=[];counts=collections.Counter();bcounts=collections.Counter()
with gzip.open(out/'cases.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        c=json.loads(line);bs=[];s=models[c['model_id']];bare={k:s[k] for k in ['unit_inventory','atom_alphabet','max_codeword_length']}
        for b in c['branches']:
            remaining=p['max_seconds']-(time.monotonic()-start)
            if remaining<=0 or Path(p['stop_marker']).exists():r=dict(status='UNKNOWN_CENSORED',witness=None,stop_reason='PHASE_CAP_OR_STOP_BEFORE_BRANCH',negative_certificate=None)
            else:r=decide_tables(**bare,groups=[g['rows'] for g in b['factors']],base_bindings=b['base_bindings'],max_nodes=p['max_nodes'],max_states=p['max_states'],max_seconds=min(p['branch_seconds'],remaining))
            cert=certificate(r['witness'],s,questions[c['question_id']]['positive_queries']) if r['status']=='POSSIBLE' else None;path=out/'branches'/(c['question_id']+'_B'+str(b['branch_index']).zfill(2)+'.json');dump(path,dict(question_id=c['question_id'],model_id=c['model_id'],branch_index=b['branch_index'],result=r,native_certificate=cert));bs.append(path.as_posix());bcounts[r['status']]+=1;dump(out/'progress.json',dict(processed_questions=len(paths),branches=sum(bcounts.values()),branch_counts=dict(bcounts),seconds=time.monotonic()-start));print(dict(question=c['question_id'],branch=b['branch_index'],status=r['status'],nodes=r.get('nodes'),seconds=time.monotonic()-start),flush=True)
        statuses=[load(x)['result']['status'] for x in bs];st='IMPOSSIBLE' if c['prefix_negative'] or statuses and all(v=='IMPOSSIBLE' for v in statuses) else 'POSSIBLE' if 'POSSIBLE' in statuses else 'UNKNOWN_CENSORED';path=out/'decisions'/(c['question_id']+'.json');dump(path,dict(question_id=c['question_id'],model_id=c['model_id'],status=st,prefix_negative=c['prefix_negative'],branch_paths=bs));paths.append(path.as_posix());counts[st]+=1
dump(out/'summary.json',dict(status='COMPLETE_EXECUTION',processed=240,registered=240,question_counts=dict(counts),branch_counts=dict(bcounts),decision_paths=paths,seconds=time.monotonic()-start,no_E611_outcomes_parsed=True,no_global_UD_filter=True))
