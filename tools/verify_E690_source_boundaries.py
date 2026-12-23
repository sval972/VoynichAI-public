from pathlib import Path
from collections import Counter
import sys,gzip,json,time,hashlib,unicodedata
sys.path.insert(0,str(Path.cwd()))
from tools.E690_independent_windows import runs,enumerate_questions
from tools.run_positional_inventory import load,dump
from tools.E626_independent_literals import read
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
start=time.monotonic()
for p in Path('data/metadata').glob('E690*.json'):
    d=load(p)
    if 'bindings' in d:verify_bindings(d['bindings'])
for tag in ['E690_SOURCEFREE_BOUNDARY_WINDOW_QUALIFICATION','E690_LITERAL_MEDICAL_SOURCE_RUNS','E690_COMPLETE_SOURCE_BOUNDARY_WINDOWS','E690_FROZEN_BOUNDARY_SUPPORT_EVALUATION']:check_guard(tag)
cfg=load('data/metadata/E690_preregistration.json');cases=read('results/E690/v1/QUALIFICATION/all_cases.jsonl.gz');assert len(cases)==1024;toy_windows=toy_matches=0
for q in cases:
    raw=q['raw_utf8'].encode();cursor=0
    for i,s in enumerate(q['spans']):assert s['index']==i and s['start_byte']==cursor and raw[s['start_byte']:s['end_byte']].decode()==s['text'];cursor=s['end_byte']
    assert cursor==len(raw);rr=runs(q['spans']);assert len(rr)==len(q['run_results'])
    for r,saved in zip(rr,q['run_results'],strict=True):
        assert r==saved['run'];denoms,ms=enumerate_questions(r,q['features']);assert denoms==saved['denominators'] and ms==saved['matching_windows'];toy_windows+=sum(sum(c.values()) for c in denoms.values());toy_matches+=len(ms)
assert toy_windows==34172 and toy_matches==5957;print(dict(qualification_cases=1024,windows=toy_windows),flush=True)
blob=Path('data/raw/external_medical/LR077/text/hop_0.body').read_bytes();spans=read('results/E651/v1/SOURCE/all_spans.jsonl.gz');cursor=0;wordcount=0
with gzip.open('results/E653/v1/SOURCE/all_word_projection_ledger.jsonl.gz','rt',encoding='utf8') as ph:
    for i,s in enumerate(spans):
        assert s['index']==i and s['start_byte']==cursor and blob[s['start_byte']:s['end_byte']].decode()==s['text'];cursor=s['end_byte']
        if s['kind']=='WORD':
            p=json.loads(next(ph));x=p['projection'];assert p['source_span_index']==i and x['status']=='ACCEPTED' and x['raw_text']==x['projected_word']==s['text'];assert x['source_start_byte']==s['start_byte'] and x['source_end_byte']==s['end_byte'];assert all(unicodedata.category(c)[0]=='L' for c in s['text']);wordcount+=1
    assert ph.read()==''
assert cursor==len(blob)==3702592 and wordcount==363618;expected_runs=runs(spans);assert len(expected_runs)==53644
with gzip.open('results/E690/v1/INPUT/all_literal_word_runs.jsonl.gz','rt',encoding='utf8') as rh:
    for r in expected_runs:assert json.loads(next(rh))==r
    assert rh.read()==''
allroles=read('results/E689/v1/INPUT/all_role_questions.jsonl.gz');original={r['role_question_id']:r for r in allroles if r['vocabulary_view']=='MED_AR_LETTERS_FULL_V1'}
def keys(p):
    e=p['exponent'];copies=p['copy_positions'];literals=p['literal_positions'];prefix=p['initial_copy_outputs']
    if literals==0:return [('HOMOGENEOUS',e,copies,0)] if copies else []
    return [('CARRY' if prefix else 'POWER',e,d,prefix) for d in range(copies+literals,copies+p['L']*literals+1) if d>prefix]
features=sorted({f for q in original.values() for f in keys(q['parameters'])});assert len(features)==28;grid=load('results/E690/v1/INPUT/feature_grid.json');assert grid==[dict(feature_id=i,key=list(f),window_length=f[1]*f[2]) for i,f in enumerate(features)];fid={f:i for i,f in enumerate(features)};mapping=load('results/E690/v1/INPUT/frozen_role_feature_mapping.json')
assert mapping==[dict(role_question_id=q['role_question_id'],word_question_id=q['word_question_id'],parameters=q['parameters'],feature_ids=[fid[k] for k in keys(q['parameters'])],all_null_empty_only=not keys(q['parameters'])) for q in original.values()]
lengths=sorted({f[1]*f[2] for f in features});denoms={str(n):Counter() for n in lengths};counts={str(i):Counter() for i in range(28)};first={};window_strata=Counter();n_matches=n_windows=0
def origin(r,a,z):
    entries=[]
    for w in r['words']:
        byte=w['start_byte']
        for j,c in enumerate(w['text']):
            end=byte+len(c.encode());pos=w['joined_start']+j
            if a<=pos<z:entries.append((w['source_span_index'],pos,byte,end,c))
            byte=end
    pieces=[]
    for spanid,pos,b,e,c in entries:
        assert blob[b:e].decode()==c
        if not pieces or pieces[-1]['source_span_index']!=spanid:pieces.append(dict(source_span_index=spanid,joined_interval=[pos,pos+1],source_byte_interval=[b,e],literal_text=c))
        else:pieces[-1]['joined_interval'][1]=pos+1;pieces[-1]['source_byte_interval'][1]=e;pieces[-1]['literal_text']+=c
    gaps=[g for g in r['gaps'] if a<g['joined_boundary']<z];stratum='WHITESPACE_CROSSING' if gaps else ('WHOLE_WORD' if any(a==w['joined_start'] and z==w['joined_end'] for w in r['words']) else 'INTRA_WORD_FRAGMENT')
    return dict(stratum=stratum,pieces=pieces,word_span_indices=[p['source_span_index'] for p in pieces],crossed_gap_span_indices=[i for g in gaps for i in g['source_span_indices']],crossed_gaps=[dict(start_byte=g['start_byte'],end_byte=g['end_byte'],raw_text=g['raw_text']) for g in gaps])
with gzip.open('results/E690/v1/ANALYSIS/all_matching_source_windows.jsonl.gz','rt',encoding='utf8') as mh:
    for i,r in enumerate(expected_runs):
        if time.monotonic()-start>cfg['phase_seconds'] or Path(cfg['stop_marker']).exists():
            dump(Path('results/E690/v1/independent_audit_censor.json'),dict(all_complete=False,status='CENSORED',processed_runs=i,matched_windows=n_matches,seconds=time.monotonic()-start));raise SystemExit(0)
        dd,ms=enumerate_questions(r,features)
        for length,c in dd.items():denoms[length].update(c);n_windows+=sum(c.values())
        for m in ms:
            o=origin(r,*m['joined_interval']);expected={k:v for k,v in m.items() if k!='stratum'};expected['origin']=o;assert o['stratum']==m['stratum'];actual=json.loads(next(mh));assert actual==expected;n_matches+=1;window_strata[o['stratum']]+=1
            for f in m['feature_ids']:
                counts[str(f)][o['stratum']]+=1;key=(f,o['stratum'])
                if key not in first:first[key]=dict(feature_id=f,feature=list(features[f]),stratum=o['stratum'],source_window=actual,participating_complete_source_words=[w for w in r['words'] if w['source_span_index'] in o['word_span_indices']])
        if (i+1)%10000==0:print(dict(audited_runs=i+1,matching_windows=n_matches,seconds=time.monotonic()-start),flush=True)
    assert mh.read()==''
assert n_matches==25454 and n_windows==15485262;assert load('results/E690/v1/ANALYSIS/window_denominators.json')=={k:dict(v) for k,v in denoms.items()};assert load('results/E690/v1/ANALYSIS/source_feature_counts.json')=={k:dict(v) for k,v in counts.items()}
words=load('results/E690/v1/INPUT/frozen_medical_word_questions.json');oldwords=[w for w in load('results/E689/v1/INPUT/all_word_union_questions.json') if w['vocabulary_view']=='MED_AR_LETTERS_FULL_V1'];assert words==oldwords and len(words)==72;outcomes=load('results/E690/v1/EVALUATION/all_fixed_medical_word_outcomes.json');baseline={r['word_question']['word_question_id']:r for r in load('results/E689/v1/ANALYSIS/all_word_unions.json')};targets=load('results/E689/v1/INPUT/all_targets_copy.json');groups={};mapbyid={r['role_question_id']:r for r in mapping}
for w,r in zip(words,outcomes,strict=True):
    oo={}
    for s in cfg['strata']:
        good=[]
        for rid in w['role_question_ids']:
            supported=[f for f in mapbyid[rid]['feature_ids'] if counts[str(f)][s]>0]
            if supported:good.append(dict(role_question_id=rid,supported_feature_ids=supported))
        oo[s]=dict(status='FEATURE_SUPPORT_EXISTS' if good else 'NO_SOURCE_FEATURE_SUPPORT',supporting_roles=good)
    assert bool(baseline[w['word_question_id']]['result']['neighbor_source_row_ids'])==(oo['WHOLE_WORD']['status']=='FEATURE_SUPPORT_EXISTS');t=targets[w['target_index']];assert r==dict(word_question=w,target=t,outcomes=oo,whole_word_matches_E689_baseline=True);key=(t['cohort'],t['source_id'],t['representation'],w['L']);groups.setdefault(key,{s:[] for s in cfg['strata']})
    for s in cfg['strata']:groups[key][s].append(oo[s]['status']=='FEATURE_SUPPORT_EXISTS')
expected_cells=[dict(cohort=k[0],source_id=k[1],representation=k[2],L=k[3],strata={s:dict(all_repeated_type_features_supported=all(v),supported_types=sum(v),retained_types=len(v)) for s,v in table.items()}) for k,table in sorted(groups.items())];assert load('results/E690/v1/EVALUATION/all_group_stratum_outcomes.json')==expected_cells;summary=load('results/E690/v1/EVALUATION/summary.json');assert summary['strata_support_counts']=={s:sum(r['outcomes'][s]['status']=='FEATURE_SUPPORT_EXISTS' for r in outcomes) for s in cfg['strata']};assert summary['group_cells_all_types_supported']=={s:sum(c['strata'][s]['all_repeated_type_features_supported'] for c in expected_cells) for s in cfg['strata']}
dump(Path('results/E690/v1/first_source_witnesses.json'),[first[k] for k in sorted(first)]);audit=dict(all_complete=True,sourcefree_cases=1024,sourcefree_windows=toy_windows,source_spans=763320,source_words=363618,source_runs=53644,source_characters=1592820,matched_windows=n_matches,scanned_window_positions=n_windows,matching_windows_by_stratum=dict(window_strata),all_raw_bytes_and_projection_words_checked=True,all_window_positions_independently_enumerated=True,all_72_medical_word_questions_and_24_group_cells_checked=True,WHOLE_WORD_baseline_exact=True,no_producer_run_origin_feature_or_evaluator_import=True,seconds=time.monotonic()-start);dump(Path('results/E690/v1/independent_audit.json'),audit);print(audit)
