"""Frozen rule-snapshot validation on owned TRAIN; no protected input path."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json,re,subprocess,sys,time
ROOT=Path(__file__).resolve().parents[1];sys.path.insert(0,str(ROOT))
from src.corpus.atomic_units import UnitMap
from tools.verify_unit_audit import independent_encode
from tools import E1566 as lifecycle,E1569_projection as projection
from tools.E1504 import archive
from tools.E1519_cost import working_set
base,encode=lifecycle.base,lifecycle.encode
OUT='results/E1570/rule_validation';REG='data/metadata/E1570_rule_registration.json';PROTOCOL='experiments/E1570_JOINT_LENGTH_TRANSPORT_PROTOCOL.md'
SNAPSHOT='results/E008/v1/mapping_inventory.json';SNAPSHOT_SHA='bb91fd7b68e1042eda554b7802ffbda08fd7bea5cab95c06729bee2e1455a746';CONVERTED='results/E008/v1/converted_loci.jsonl.gz';CONVERTED_SHA='b25d5ac56490cfa4645d89bf4ed66074f52ea0c6a8ad2d49cc8ca75be4a2bbd8'
SOURCES={SNAPSHOT:SNAPSHOT_SHA,CONVERTED:CONVERTED_SHA}


class UnmappedGroupingWord(ValueError):pass


def compile_snapshot(snapshot):
    assert set(snapshot)=={'ZL','IT'};models={}
    for s,info in snapshot.items():
        assert info['input_alphabet']==projection.SOURCE_INFO[s][0] and info['target']=='STA1 detailed';rules=info['scoped_rules'];assert rules and rules==sorted(rules,key=lambda r:r['source_line']) and len({r['source_line'] for r in rules})==len(rules)
        assert all(set(r)=={'code','spelling','source_line'} and type(r['source_line']) is int and 5<=r['source_line']<=4096 and re.fullmatch('[A-Z][1-9a-z]',r['code']) and re.fullmatch('[a-z]+',r['spelling']) for r in rules)
        text=['##BIT STA1 '+info['input_alphabet'],'#=~','<(comment)>','#(comment) ']+['']*(max(r['source_line'] for r in rules)-4)
        for r in rules:text[r['source_line']-1]=r['code']+' '+r['spelling']
        model=UnitMap('\n'.join(text)+'\n');assert [r.__dict__ for r in model.rules]==rules;models[s]=model
    return models


def encode_word(word,source,snapshot,models,audit):
    assert source in ('ZL','IT') and isinstance(word,str) and re.fullmatch('[a-z]+',word)
    if audit:
        try:spans=independent_encode(word,snapshot[source]['scoped_rules'])
        except AssertionError as e:raise UnmappedGroupingWord('Unmapped canonical grouping') from e
        units=[r['code'] for r in spans];inverse={r['code']:r['spelling'] for r in snapshot[source]['scoped_rules']};assert ''.join(inverse[u] for u in units)==word
        return units,spans
    try:return models[source].encode(word)
    except ValueError as e:
        if 'Unmapped lowercase input' in str(e):raise UnmappedGroupingWord('Unmapped canonical grouping') from e
        raise


def validate(snapshot,converted,split,folds,audit,budget,check_shape=True):
    models=compile_snapshot(snapshot);caches={s:{} for s in snapshot};hashes={s:sha256() for s in snapshot};counts=Counter();loci={s:set() for s in snapshot};policies=Counter();rows=0
    for line in converted.splitlines():
        if not line.strip():continue
        budget();r=json.loads(line);rows+=1;s=r['source'];assert s in snapshot and r['source_sha256']==projection.SOURCE_INFO[s][1] and r['alphabet']==snapshot[s]['input_alphabet'] and r['split']=='train' and split[r['folio_group']]['split']=='train' and r['fold']==folds[r['folio_group']];source,policy=r['view'].split('|');assert source==s and policy in projection.POLICIES;policies[r['view']]+=1
        if policy!='strict-v1':continue
        assert r['locus_id'] not in loci[s] and r['locus_id'].rsplit('.',1)[0] in split[r['folio_group']]['pages'];loci[s].add(r['locus_id']);assert len(r['tokens'])==len(r['units'])==len(r['spans'])
        for index in range(1,len(r['tokens'])):
            w=r['tokens'][index];expected_units=r['units'][index];expected_spans=r['spans'][index];projection.unit_count(w,expected_units,expected_spans,audit)
            if w not in caches[s]:caches[s][w]=encode_word(w,s,snapshot,models,audit)
            units,spans=caches[s][w];assert units==expected_units and spans==expected_spans;hashes[s].update(encode([r['locus_id'],index,sha256(w.encode()).hexdigest(),units,spans]));counts[s]+=1
    if check_shape:assert rows==7834 and counts=={'ZL':5000,'IT':12676} and {s:len(xs) for s,xs in loci.items()}=={'ZL':682,'IT':1575}
    bundle=dict(format='frozen-canonical-group-count-rules-v1',source_mapping_snapshot_sha256=SNAPSHOT_SHA,maps=snapshot,no_query_fit=True,no_protected_source=True,word_tokenization_unchanged=True,not_physical_alphabet_or_new_STA_transcription=True)
    certificate=dict(status='RULES_VALIDATED_ON_STRICT_TRAIN',source_payload_scope='OWNED_TRAIN_ONLY',total_policy_rows=rows,policy_counts=dict(policies),strict_loci={s:len(xs) for s,xs in loci.items()},tail_word_occurrences=dict(counts),unique_tailwords={s:len(c) for s,c in caches.items()},rule_counts={s:len(info['scoped_rules']) for s,info in snapshot.items()},canonical_identity_digests={s:h.hexdigest() for s,h in hashes.items()},both_encode_and_decode_exact=True,actual_MSword1_unused_for_scored_features=True)
    return bundle,certificate


def finalize(bundle,certificate,audit,freeze,out,seconds,peak,consumed):
    phase='auditor' if audit else 'producer';bundle=json.loads(encode(bundle));certificate=json.loads(encode(certificate))
    if audit:
        r=base.load(out+'/producer_complete.json');assert r['freeze_commit']==freeze and r['outputs']=={out+'/producer_rules.json':base.sha(out+'/producer_rules.json'),out+'/producer_certificate.json':base.sha(out+'/producer_certificate.json')};assert bundle==base.load(out+'/producer_rules.json') and certificate==base.load(out+'/producer_certificate.json')
    p=out+f'/{phase}_rules.json';c=out+f'/{phase}_certificate.json';base.write(p,bundle);base.write(c,certificate);r=dict(status='AUDIT_PASS' if audit else 'COMPLETE',freeze_commit=freeze,outputs={p:base.sha(p),c:base.sha(c)},seconds=seconds,peak_working_set_bytes=peak,sources_consumed=consumed,protected_source_payload_reads=0);base.write(out+f'/{phase}_complete.json',r);return r


def owned(path):
    rules=[dict(code=c,spelling=w,source_line=i+5) for i,(c,w) in enumerate((('A1','a'),('B1','b'),('C1','c'),('E1','e'),('Q1','q'),('Y1','y'),('K1','aa'),('K2','ee'),('K3','ab'),('K4','bc')))];snapshot={s:dict(input_alphabet=info[0],target='STA1 detailed',scoped_rules=rules,mapping_file='OWNED',source_sha256='0'*64) for s,info in projection.SOURCE_INFO.items()};models=compile_snapshot(snapshot);words=['a','q','qy','aaaa','qaaaey','abc','abcbc','bca','eeaa']
    for s in snapshot:
        for w in words:assert encode_word(w,s,snapshot,models,False)==encode_word(w,s,snapshot,models,True)
        for audit in (False,True):
            try:encode_word('z',s,snapshot,models,audit)
            except UnmappedGroupingWord:pass
            else:raise AssertionError('unmapped accepted')
    records=[]
    for s,info in projection.SOURCE_INFO.items():
        tokens=['a','q','qy','aaaa'];pairs=[encode_word(w,s,snapshot,models,False) for w in tokens];records.append(dict(source=s,source_sha256=info[1],alphabet=info[0],split='train',folio_group='f8',fold=0,view=s+'|strict-v1',locus_id='f8r.1',tokens=tokens,units=[p[0] for p in pairs],spans=[p[1] for p in pairs]))
    raw=b''.join((json.dumps(r)+'\n').encode() for r in records);split={'f8':dict(split='train',pages=['f8r'])};folds={'f8':0};results=[validate(snapshot,raw,split,folds,audit,lambda:None,False) for audit in (False,True)];assert results[0]==results[1];out=path+'/finalizer_control';finalize(*results[0],False,'0'*40,out,0.,0,[]);assert finalize(*results[1],True,'0'*40,out,0.,0,[])['status']=='AUDIT_PASS'
    return dict(status='PASS',source_payload_reads=0,source_line_priority_and_overlap_preserved=True,reconstructed_rules_exact=True,independent_old_spanpacking_primitive_only=True,unmapped_word_refused=True,strict_TRAIN_owned_full_pipeline=True,actual_finalizer_paths_exercised=True,no_raw_rulefile_or_verifier_main=True)


def main():
    if '--owned' in sys.argv:
        path=OUT+'/qualification/'+str(time.time_ns());base.write(path+'/started.json',dict(source_payload_reads=0,code_sha256=base.sha('tools/E1570_rules.py')))
        try:t=time.monotonic();r=owned(path)|dict(seconds=time.monotonic()-t);base.write(path+'/complete.json',r);print(json.dumps(r|dict(receipt=path+'/complete.json')));return
        except BaseException as e:base.write(path+'/original_failure.json',dict(error_type=type(e).__name__,error=str(e),source_payload_reads=0));raise
    reg=base.load(REG);assert reg['sources']==SOURCES and all(base.sha(p)==h for p,h in reg['bindings'].items()) and base.load(reg['qualification'])['status']=='PASS';audit='--audit' in sys.argv;phase='auditor' if audit else 'producer';freeze=sys.argv[sys.argv.index('--freeze-commit')+1];assert len(freeze)==40 and subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()==freeze
    for p in (REG,PROTOCOL,'tools/E1570_rules.py'):assert sha256(subprocess.check_output(['git','show',f'{freeze}:{p}'],cwd=ROOT)).hexdigest()==base.sha(p)
    base.write(OUT+f'/{phase}_started.json',dict(freeze_commit=freeze,sources=SOURCES,protected_source_payload_reads=0));start=time.monotonic();peak=0;consumed=[]
    def budget():
        nonlocal peak
        assert time.monotonic()-start<60,'TIME_CAP';peak=max(peak,working_set());assert peak<256*1024**2,'MEMORY_CAP'
    try:
        saved=[]
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('x',encoding='utf8') as journal:
            for p,h in SOURCES.items():
                budget();consumed.append(p);journal.write(json.dumps(dict(path=p,sha256=h))+'\n');journal.flush()
                if p.endswith('.gz'):raw=archive.read_once(p,h,cap=64*1024**2)
                else:raw=(ROOT/p).read_bytes();assert len(raw)<4*1024**2 and sha256(raw).hexdigest()==h
                saved.append(raw)
            bundle,certificate=validate(json.loads(saved[0]),saved[1],base.load('data/metadata/folio_split.json'),base.load('data/metadata/E005_development_folds.json')['folds'],audit,budget)
        budget();print(json.dumps(finalize(bundle,certificate,audit,freeze,OUT,time.monotonic()-start,peak,consumed)))
    except BaseException as e:base.write(OUT+f'/{phase}_original_failure.json',dict(error_type=type(e).__name__,error=str(e),sources_consumed=consumed,planned_protected_passes_retired=True,no_real_validation_retry=True));raise


if __name__=='__main__':main()
