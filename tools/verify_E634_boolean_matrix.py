"""Independent input/class/transport audit of the preserved control-gate stop."""
from pathlib import Path
import sys,time,json,hashlib,math,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
from tools.E626_independent_literals import read,certificate,formal_extension
start=time.monotonic()
for n in ['preregistration','input_freeze','output_freeze','audit_method_freeze']:verify_bindings(load('data/metadata/E634_'+n+'.json')['bindings'])
for tag in ['E634_BOOLEAN_REPLAY_PREPARATION','E634_FRESH_BOOLEAN_MATRIX']:check_guard(tag)
out=Path('results/E634/v1');summary=load(out/'summary.json');assert summary['status']=='CONTROL_GATE_NOT_MET' and summary['control_gate'] is False and not summary['halt'];cases=read(out/'cases_without_answers.jsonl.gz');classes=read(out/'classes_without_answers.jsonl.gz');bycase={c['case_id']:c for c in cases};byclass={c['class_id']:c for c in classes};assert len(cases)==len(bycase)==64 and len(classes)==len(byclass)==32
packs={18:{m['model_id']:m for m in load('results/E622/v1/NATIVE/models.json')},42:{m['model_id']:m for m in load('results/E631/v1/models.json')}}
def sig(s):
    ids={};patterns=[]
    for group in s['observed_option_groups']:
        for raw in group:
            pattern=[]
            for a in raw:
                if a not in ids:ids[a]=len(ids)
                pattern.append(ids[a])
            patterns.append(pattern)
    D=sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1));assert D>=len(s['unit_inventory']);flat=dict(plaintext_words=s['plaintext_words'],unit_inventory=s['unit_inventory'],max_codeword_length=s['max_codeword_length'],raw_pattern=patterns,both_original_and_auxiliary_capacity_must_be_sufficient=True);payload=dict(flat_positive_pattern_payload=flat,option_group_sizes=[len(g) for g in s['observed_option_groups']],query_units_and_patterns=[],positive_disjunction_capacity_only=True);return hashlib.sha256(json.dumps(payload,sort_keys=True,separators=(',',':')).encode()).hexdigest(),payload,ids
signatures={};expectedclasses={};baseline={}
for c in cases:
    sample=c['sample_groups'];mid=c['model_id'];m=packs[sample][mid];assert c['case_id']=='S'+str(sample)+'_'+mid and c['spec']==m['spec'] and c['kind']==m['kind'];assert set(c)=={'case_id','model_id','kind','sample_groups','class_id','source_table_path','spec','source','view','direction','old_model_ids'}
    for k in ['source','view','direction','old_model_ids']:assert c[k]==m[k]
    stage='E632' if sample==42 else 'E625' if c['kind']=='KNOWN_BLIND_BASE' else 'E626';assert c['source_table_path']=='results/'+stage+'/v1/cases/'+mid+'.jsonl.gz';source,=read(c['source_table_path']);assert source['model_id']==mid and source['kind']==c['kind'] and source['tables']['status']=='COMPLETE';baseline[c['case_id']]=source['result'];digest,payload,ids=sig(c['spec']);signatures[c['case_id']]=(digest,payload,ids);identity=(c['kind'],sample,digest)
    if identity not in expectedclasses:expectedclasses[identity]=[]
    expectedclasses[identity].append(c['case_id']);cl=byclass[c['class_id']];assert cl['kind']==c['kind'] and cl['sample_groups']==sample and cl['signature']==digest and cl['payload']==payload
    if cl['representative_case_id']==c['case_id']:assert cl['spec']==c['spec'] and cl['groups']==[[r['bindings'] for r in g['rows']] for g in source['tables']['tables']]
for i,((kind,sample,digest),members) in enumerate(expectedclasses.items()):
    cl=classes[i];assert cl['class_id']=='C'+str(i).zfill(3) and cl['members']==members and cl['representative_case_id']==members[0]
assert all(cl['kind']=='KNOWN_BLIND_BASE' for cl in classes[:16]) and all(cl['kind']=='NATIVE_ROUTE_UNION' for cl in classes[16:])
def certain(s,key):
    words=sorted(set(map(tuple,s['plaintext_words'])));encoded={}
    for i,w in enumerate(words):
        if set(w)<=set(key):encoded.setdefault(''.join(key[u] for u in w),[]).append(i)
    return [[[j,i] for j,raw in enumerate(sorted(set(g),key=lambda r:(len(r),r))) for i in encoded.get(raw,[])] for g in s['observed_option_groups']]
fresh={};freshcounts=collections.Counter();freshby={};paired=0
assert len(summary['decision_paths'])==summary['processed_classes']==16
for i,path in enumerate(summary['decision_paths']):
    cl=classes[i];r0=load(path);r=r0['result'];assert path=='results/E634/v1/decisions/'+cl['class_id']+'.json' and r0['class_id']==cl['class_id'] and r0['representative_case_id']==cl['representative_case_id'] and r0['no_old_supplied_word_or_teacher_seed'];assert r['status'] in ['POSSIBLE','UNKNOWN_CENSORED'] and [x['case_id'] for x in r0['projections']]==cl['members'];ss=cl['spec'];sourcekey=None
    if r['status']=='POSSIBLE':
        w=r['witness'];sourcekey=dict(w['bindings']);assert len(sourcekey)==len(w['bindings']);cert=certificate(sourcekey,ss);assert cert['full_completion_count']==w['full_completion_count'] and cert['unassigned_units']==w['unassigned_units'] and len(w['chosen_input_row_indices'])==len(cl['groups'])
        for group,j in zip(cl['groups'],w['chosen_input_row_indices']):assert all(sourcekey[u]==v for u,v in group[j])
    else:assert r['witness'] is None and r['stop_reason']
    for projection in r0['projections']:
        cid=projection['case_id'];c=bycase[cid];ts=c['spec'];assert projection['status']==r['status'] and cid not in fresh;pcert=None;formal=None
        if sourcekey is not None:
            sourceids=signatures[cl['representative_case_id']][2];targetids=signatures[cid][2];reverse={j:a for a,j in targetids.items()};rename={a:reverse[j] for a,j in sourceids.items()};assert all(set(v)<=set(rename) for v in sourcekey.values());expected={u:''.join(rename[a] for a in v) for u,v in sourcekey.items()};w=projection['witness'];assert dict(w['bindings'])==expected;pcert=certificate(expected,ts);assert pcert['full_completion_count']==w['full_completion_count'] and pcert['unassigned_units']==w['unassigned_units'] and w['source_completion_count']==r['witness']['full_completion_count'] and w['certain_option_lexical_witness_indices']==certain(ts,expected) and w['atom_bijection']==[[a,rename[a]] for a in sourceids];formal=formal_extension(expected,ts);paired+=1
        else:assert projection['witness'] is None
        fresh[cid]=dict(status=r['status'],certificate=pcert,formal_extension=formal);freshcounts[r['status']]+=1;freshby.setdefault(str(c['sample_groups']),collections.Counter())[r['status']]+=1
assert len(fresh)==summary['processed_cases']==32 and dict(freshcounts)==summary['counts'] and {k:dict(v) for k,v in freshby.items()}==summary['counts_by_kind_sample']['KNOWN_BLIND_BASE'];assert freshby['18']['POSSIBLE']==8 and freshby['42']['POSSIBLE']==8 and freshby['18']['POSSIBLE']<12
nativeids={c['case_id'] for c in cases if c['kind']=='NATIVE_ROUTE_UNION'};assert set(summary['not_run_case_ids'])==nativeids and not nativeids&set(fresh)
answers={};bestcounts={};bestformal={};missed=[]
for cid,c in bycase.items():
    s=c['spec'];old=baseline[cid];new=fresh.get(cid,dict(status='NOT_RUN',certificate=None,formal_extension=None));priorcert=None;priorformal=None
    if old['status']=='POSSIBLE':
        priorcert=certificate(dict(old['witness']['bindings']),s);assert priorcert['full_completion_count']==old['witness']['full_completion_count'];priorformal=formal_extension(dict(priorcert['bindings']),s)
        if new['status']!='POSSIBLE' and c['kind']=='KNOWN_BLIND_BASE':missed.append(cid)
    assert not (old['status']=='POSSIBLE' and new['status']=='IMPOSSIBLE');ordinary='POSSIBLE' if new['certificate'] or priorcert else 'UNKNOWN_CENSORED';formal='POSSIBLE' if new['formal_extension'] or priorformal else 'UNKNOWN_CENSORED';sample=str(c['sample_groups']);kind=c['kind'];bestcounts.setdefault(kind,{}).setdefault(sample,collections.Counter())[ordinary]+=1;bestformal.setdefault(kind,{}).setdefault(sample,collections.Counter())[formal]+=1;answers[cid]=dict(model_id=c['model_id'],kind=kind,sample_groups=c['sample_groups'],fresh_status=new['status'],fresh_certificate=new['certificate'],fresh_formal_extension=new['formal_extension'],baseline_status=old['status'],prior_positive_retained=priorcert is not None,best_ordinary_status=ordinary,best_formal_status=formal)
assert 'Ran 21 tests' in (out/'fixtures.txt').read_text(encoding='utf8') and time.monotonic()-start<1200
priorpaths=['results/E629/v1/positive_proofs_AUDIT_DERIVED.json','results/E628/v1/audited_control_answers.json','results/E632/v1/positive_proofs_AUDIT_DERIVED.json'];dump(out/'unchanged_prior_evidence_bindings.json',{x:sha(x) for x in priorpaths});dump(out/'audited_matrix_answers.json',answers);dump(out/'independent_boolean_matrix_audit.json',dict(status='pass_exact_classes_transports_and_control_gate_stop',P1=True,P2=True,P3=True,P4=True,P5=True,original_cases=64,prepared_classes=32,searched_classes=16,searched_original_control_cases=32,native_cases_not_run=32,fixtures=21,fresh_control_counts={k:dict(v) for k,v in freshby.items()},fresh_control_positive_transports=paired,old_control_positives_not_recovered_fresh=missed,best_ordinary_counts={k:{s:dict(v) for s,v in by.items()} for k,by in bestcounts.items()},best_formal_counts={k:{s:dict(v) for s,v in by.items()} for k,by in bestformal.items()},control_gate_correctly_not_met=True,no_new_native_result=True,no_adapter_compiler_or_search_import=True,seconds=time.monotonic()-start));print(dict(status='AUDITED_CONTROL_GATE_STOP',fresh={k:dict(v) for k,v in freshby.items()},native_not_run=32))
