from pathlib import Path
from hashlib import sha256
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()));sys.set_int_max_str_digits(0)
from tools.run_positional_inventory import load,dump,sha,readgz
from tools.run_E211_context_graph import serialize
from tools.E212_context_helpers_v2 import paragraph
from tools.E221_trigram_helpers import count_context,model_weights
from src.statistics.exact_ngram_key import ExactNgramKey,count_streams

if __name__=='__main__':
    O=Path('results/E221/v1');reg=load('data/metadata/E221_preregistration.json')
    for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
    assert load('results/E220/v1/summary.json')['joint_mathematical_qualification'] and not (O/'context_counts.json').exists()
    begin=time.perf_counter();letters=load('results/E218/v1/letters.json');roles=load('results/E212/v2/roles_frozen.json');allcounts={};weights={};exposure={}
    old=load('results/E212/v2/context_counts.json')
    for lang in ('LA','EN'):
        permitted=set(roles[lang]['context_fit']);remaining=100000;parts=[];audit=[]
        for p in readgz(f'results/E087/v1/{lang}/paragraph_spans.jsonl.gz'):
            assert p['usage']=='fit'
            if p['group'] not in permitted:continue
            text,ids=paragraph(p)
            if not text:continue
            used=text[:remaining];parts.append(used)
            audit.append(dict(language=lang,group=p['group'],paragraph_id=p['paragraph_id'],source_paragraph_stream_sha256=sha256(text.encode()).hexdigest(),eligible_span_ids=ids,used_characters=len(used),source_characters=len(text),truncated=len(used)<len(text)))
            remaining-=len(used)
            if not remaining:break
        assert remaining==0 and audit==readgz(f'results/E212/v2/context_fit_{lang}.jsonl.gz')
        c=count_context(parts,letters);assert {k:v for k,v in c.items() if k!='triples'}==old[lang]
        allcounts[lang]=c;weights[lang]={o:model_weights(c,letters,o) for o in (2,3)}
        exposure[lang]=dict(role='E087_FIT_PRIOR_EXPOSED_E212_CONTEXT_FIT',characters=100000,paragraphs=len(parts),context_groups=sorted(permitted),unchanged_prefix_audit=True)
    dump(O/'context_counts.json',allcounts);dump(O/'context_weights.json',{lang:{str(o):[dict(term=list(t),weight=serialize(w)) for t,w in weights[lang][o].items()] for o in (2,3)} for lang in ('LA','EN')})
    dump(O/'context_exposure.json',dict(languages=exposure,no_new_native_CAL_FINAL_or_probe_prefix=True,normalization='E212 unchanged canonical23',prior_exposed_not_fresh_heldout=True))
    requests=load('results/E218/v1/requests.json');ledger=load('results/E218/v1/audit_only_truth.json');candidates=[];scores=[]
    for i,(r,tr) in enumerate(zip(requests,ledger)):
        local=[]
        for arm in ('MATCHING','OTHER_LANGUAGE'):
            saved=load(f'results/E218/v1/searches/{i:02d}_{arm}.json')
            for j,z in enumerate(saved['result']['restarts']):local.append(dict(origin=arm,restart=j,key=z['key']))
        local.append(dict(origin='AUDIT_TRUE_KEY_NOT_RECOVERY',restart=None,key=tr['truth_key']))
        candidates.append(dict(request_index=i,request_id=r['request_id'],candidates=local))
        for lang in ('LA','EN'):
            for order in (2,3):
                g=ExactNgramKey(count_streams([r['symbols']],23,order),weights[lang][order],23,order)
                for j,z in enumerate(local):scores.append(dict(request_index=i,request_id=r['request_id'],model_language=lang,order=order,candidate_index=j,score=serialize(g.score(z['key']))))
        dump(O/'progress.json',dict(requests=i+1,scores=len(scores),seconds=time.perf_counter()-begin));print(load(O/'progress.json'),flush=True)
        if time.perf_counter()-begin>1200:dump(O/'incomplete.json',dict(gates_not_scored=True));sys.exit(2)
    assert len(candidates)==16 and len(scores)==576;dump(O/'candidates.json',candidates);dump(O/'scores.json',scores);dump(O/'execution.json',dict(requests=16,scores=576,seconds=time.perf_counter()-begin,no_search=True,oracle_inserted_diagnostic_only=True))
