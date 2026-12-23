from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json,itertools,math,time,collections,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.cartesian_observation_union import unite_cartesian
from src.statistics.codeword_decodability import remainder_decision
from tools.E569_product_automaton_oracle import decide as product_decide
p=load('data/metadata/E622_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E622/v1');out.mkdir(parents=True,exist_ok=False);qual=out/'QUAL';native=out/'NATIVE';qual.mkdir();native.mkdir();(qual/'model_batches').mkdir();(qual/'query_batches').mkdir();start=time.monotonic();stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_cartesian_observation_union'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==8
families={};udcache={};masks={};modelpaths=[];modelbatch=[];overlap=collections.Counter();projected=0
def family(s):
    identity=json.dumps({k:s[k] for k in ['plaintext_words','unit_inventory','atom_alphabet','max_codeword_length']},sort_keys=True)
    if identity in families:return families[identity]
    units=s['unit_inventory'];L=s['max_codeword_length'];values=[''.join(v) for n in range(1,L+1) for v in itertools.product(s['atom_alphabet'],repeat=n)];keys=[dict(zip(units,v)) for v in itertools.permutations(values,len(units))];assert len(keys) in [120,1320];raw_masks={};word_masks={};encoded=[];udmask=0
    for i,key in enumerate(keys):
        wm={tuple(w):''.join(key[u] for u in w) for w in s['plaintext_words']};encoded.append(wm);flag=1<<i
        for raw in set(wm.values()):raw_masks[raw]=raw_masks.get(raw,0)|flag
        for word,raw in wm.items():word_masks.setdefault(word,{})[raw]=word_masks.setdefault(word,{}).get(raw,0)|flag
        codes=tuple(sorted(key.values()))
        if codes not in udcache:
            a=remainder_decision(list(codes));b=product_decide(list(codes));assert a['status']==b['status']=='COMPLETE' and a['uniquely_decodable']==b['uniquely_decodable'];udcache[codes]=a['uniquely_decodable']
        if udcache[codes]:udmask|=flag
    result=dict(keys=keys,encoded=encoded,raw_masks=raw_masks,word_masks=word_masks,udmask=udmask,fullmask=(1<<len(keys))-1);families[identity]=result;return result
def flush_models():
    if modelbatch:
        path=qual/'model_batches'/('batch_'+str(len(modelpaths)).zfill(3)+'.jsonl.gz');savegz(path,modelbatch);modelpaths.append(path.as_posix());modelbatch.clear()
for m in load('results/E598/v1/models.json'):
    s=m['spec'];choices=list(itertools.product(*s['observed_option_groups']));members=[dict(s,observed_option_groups=[[raw] for raw in route]) for route in choices];joined=unite_cartesian(members,len(s['observed_option_groups']));assert joined['union_model']==s;f=family(s);umask=f['fullmask']
    for group in s['observed_option_groups']:
        groupmask=0
        for raw in group:groupmask|=f['raw_masks'].get(raw,0)
        umask&=groupmask
    cellmasks=[]
    for route in choices:
        mask=f['fullmask']
        for raw in route:mask&=f['raw_masks'].get(raw,0)
        cellmasks.append(mask)
    cmask=0
    for mask in cellmasks:cmask|=mask
    assert umask==cmask;sum_counts=sum(v.bit_count() for v in cellmasks);ud_count=(umask&f['udmask']).bit_count();sum_ud=sum((v&f['udmask']).bit_count() for v in cellmasks);overlap['ordinary_overlapping_models']+=sum_counts>umask.bit_count();overlap['formal_UD_overlapping_models']+=sum_ud>ud_count;certificate=None
    if umask:
        i=(umask&-umask).bit_length()-1;full=f['keys'][i];wm=f['encoded'][i];words=sorted(wm);selected=[next(w for w in words if wm[w] in group) for group in s['observed_option_groups']];needed={u for w in selected for u in w};key={u:full[u] for u in sorted(needed)};outputs={''.join(key[u] for u in w) for w in words if set(w)<=needed};compatible=[j for j,route in enumerate(choices) if all(raw in outputs for raw in route)];cylinder=0
        for j,k in enumerate(f['keys']):
            if all(k[u]==v for u,v in key.items()):cylinder|=1<<j
        D=sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1));count=math.perm(D-len(key),len(s['unit_inventory'])-len(key));assert compatible and cylinder.bit_count()==count and cylinder&~umask==0 and all(cylinder&~cellmasks[j]==0 for j in compatible);certificate=dict(bindings=[[u,key[u]] for u in sorted(key)],unrestricted_completion_count=count,guaranteed_member_indices=compatible);projected+=1
    modelbatch.append(dict(model_id=m['model_id'],joined=joined,ordinary_full_key_mask=hex(umask),formal_UD_full_key_mask=hex(umask&f['udmask']),ordinary_count=umask.bit_count(),sum_member_ordinary_counts=sum_counts,formal_UD_count=ud_count,sum_member_formal_UD_counts=sum_ud,partial_projection=certificate));masks[m['model_id']]=(umask,cmask,f);assert time.monotonic()-start<p['max_seconds']
    if len(modelbatch)>=1000:flush_models()
flush_models();qpaths=[];batch=[];qcount=0
with gzip.open('results/E598/v1/queries.jsonl.gz','rt',encoding='utf8') as source:
    for line in source:
        q=json.loads(line);a,b,f=masks[q['model_id']];querymask=f['fullmask']
        for word,raw in q['constraints']:querymask&=f['word_masks'][tuple(word)].get(raw,0)
        assert a&querymask==b&querymask and a&querymask&f['udmask']==b&querymask&f['udmask'];batch.append(dict(query_id=q['query_id'],model_id=q['model_id'],ordinary_full_keys=(a&querymask).bit_count(),formal_UD_full_keys=(a&querymask&f['udmask']).bit_count()));qcount+=1
        if len(batch)>=1000:
            path=qual/'query_batches'/('batch_'+str(len(qpaths)).zfill(4)+'.jsonl.gz');savegz(path,batch);qpaths.append(path.as_posix());batch.clear();dump(qual/'progress.json',dict(models=len(masks),queries=qcount,seconds=time.monotonic()-start))
if batch:path=qual/'query_batches'/('batch_'+str(len(qpaths)).zfill(4)+'.jsonl.gz');savegz(path,batch);qpaths.append(path.as_posix())
assert len(masks)==8696 and qcount==279885;dump(qual/'summary.json',dict(status='ALL_LITERAL_FAMILY_UNIONS_AGREE',models=8696,questions=qcount,positive_partial_projections=projected,overlap=dict(overlap),model_batches=modelpaths,query_batches=qpaths,complete_full_keys_per_mode=dict(BINARY=120,PUA_EXTRA=1320),seconds=time.monotonic()-start))
oldmodels={m['model_id']:m['spec'] for m in load('results/E610/v1/models.json')};ledger={m['model_id']:m for m in load('results/E610/v1/model_augmentation_ledger.json')};records=[];scopes=[]
for mid in sorted(ledger):
    m=ledger[mid]
    if m['kind']=='KNOWN':records.append(dict(model_id='K'+str(len(records)).zfill(4),kind='KNOWN_BLIND_BASE',source=m['identity']['source'],view=m['identity']['view'],direction='FORMAL_FORWARD',old_model_ids=[mid],spec=oldmodels[mid]))
assert len(records)==16;grouped={}
for cell in load('results/E590/v1/native_cells.json'):
    if cell['max_codeword_length']==2:
        c=cell['source_cell'];grouped.setdefault((c['source'],c['direction'],c['view']),[]).append((c['route_index'],cell['model_id']+'_18'))
for index,(axes,items) in enumerate(sorted(grouped.items())):
    items=sorted(items);assert [i for i,mid in items]==list(range(16));mids=[mid for i,mid in items];r=unite_cartesian([oldmodels[mid] for mid in mids],6);assert r['member_count']==16;records.append(dict(model_id='U'+str(index).zfill(4),kind='NATIVE_ROUTE_UNION',source=axes[0],direction=axes[1],view=axes[2],old_model_ids=mids,union_bridge={k:v for k,v in r.items() if k!='union_model'},spec=r['union_model']))
assert len(records)==32 and len(grouped)==16
for m in records:
    s=m['spec'];observed={c for g in s['observed_option_groups'] for raw in g for c in raw};fresh=len(set(s['atom_alphabet'])-observed);M=len(s['unit_inventory']);D=sum(len(s['atom_alphabet'])**n for n in range(1,s['max_codeword_length']+1));scopes.append(dict(model_id=m['model_id'],kind=m['kind'],source=m['source'],direction=m['direction'],view=m['view'],original_atoms=len(s['atom_alphabet']),original_domain=D,units=M,groups=len(s['observed_option_groups']),fresh_atoms=fresh,formal_UD_F_ge_M_scope_supported=fresh>=M,unsupported_scope_not_negative=True))
dump(native/'models.json',records);dump(native/'model_scope_ledger.json',scopes);savegz(native/'questions.jsonl.gz',[dict(question_id='B'+str(i).zfill(3),model_id=m['model_id'],kind=m['kind'],positive_queries=[],old_model_ids=m['old_model_ids']) for i,m in enumerate(records)]);assert sum(x.stat().st_size for x in out.rglob('*') if x.is_file())<=p['max_artifact_bytes'];assert time.monotonic()-start<p['max_seconds'];dump(out/'summary.json',dict(status='COMPLETE_QUALIFICATION_AND_INPUT_PACK',sourcefree_models=8696,sourcefree_questions=279885,fixtures=8,native_union_models=16,native_base_members=256,known_blind_models=16,new_blind_questions=32,native_cipher_search_performed=False,formal_scope_supported=sum(r['formal_UD_F_ge_M_scope_supported'] for r in scopes),seconds=time.monotonic()-start));print(load(out/'summary.json'))
