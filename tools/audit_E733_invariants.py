"""Independent exact positional-sum semiring; no producer invariant imports."""
from pathlib import Path
from datetime import datetime,timezone
from collections import Counter,defaultdict
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,readgz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
for n in ['preregistration','code_freeze','output_freeze','audit_code_freeze']:verify_bindings(load('data/metadata/E733_'+n+'.json')['bindings'])
rr=[dict(id='ID',u='',v='',w='')]+load('results/E732/v1/compiled_inventory.json')['rules'];lookup={r['id']:r for r in rr}
old=readgz('results/E732/v1/block_consistency.jsonl.gz');records=readgz('results/E733/v1/block_invariants.jsonl.gz');assert len(old)==len(records)==534
categories=Counter();failures=Counter();subsets=defaultdict(Counter);arcs_checked=0;positions_checked=0;witnesses=0;exact=0

def embed(surface,runs):
    # Enumerate all possible next ends instead of producer's greedy matcher.
    ends={0};placements=[];cursor=0
    for run in runs:
        choices=[i for start in ends for i in range(start,len(surface)-len(run['units'])+1) if surface[i:i+len(run['units'])]==run['units']]
        if not choices:return dict(compatible=False,vacuous=not runs,placements=placements,first_unmatched_run=dict(run))
        first=min(choices);placements.append(dict(word_index=run['word_index'],source_start=run['start'],source_end=run['end'],surface_start=first,surface_end=first+len(run['units'])))
        ends={i+len(run['units']) for i in choices};cursor=first+len(run['units'])
    return dict(compatible=True,vacuous=not runs,placements=placements,first_unmatched_run=None)

for original,row in zip(old,records):
    for k in ['case','block_ordinal','group_id','quality_stratum','source_layer_stratum','pair_ids']:assert row[k]==original[k]
    assert row['old_disposition']==original['disposition']
    if original['disposition']!='READY':assert row['diagnostic_status']=='NOT_RUN_OLD_DISPOSITION';continue
    inv=row['invariants'];assert inv['status']=='EXACT' and row['diagnostic_status']=='EXACT';words=original['words'];offsets=[];width=0
    for word in words:offsets.append(width);width+=len(word)
    # Values are (path count, exact counts of all paths consuming each position).
    frontier={'':(1,[0]*width)};expected_arcs=[];expected_levels=[{'':1}]
    for j,word in enumerate(words):
        after={};local=[]
        for prefix,(number,vec) in frontier.items():
            for r in rr:
                midlen=len(word)-len(prefix)-len(r['u'])
                if midlen<0:continue
                middle=word[len(prefix):len(prefix)+midlen]
                if word!=prefix+middle+r['u']:continue
                if j==len(words)-1 and r['v']:continue
                if j<len(words)-1 and words[j+1][:len(r['v'])]!=r['v']:continue
                mask=set(range(len(prefix)))|set(range(len(word)-len(r['u']),len(word)))
                oldnum,oldvec=after.get(r['v'],(0,[0]*width));summed=[a+b for a,b in zip(oldvec,vec)]
                for p in mask:summed[offsets[j]+p]+=number
                after[r['v']]=(oldnum+number,summed)
                local.append(dict(from_prefix=prefix,to_prefix=r['v'],rule_id=r['id'],middle_start=len(prefix),middle_end=len(word)-len(r['u']),emission=middle+r['w']))
        frontier=after;expected_levels.append({p:v[0] for p,v in frontier.items()});expected_arcs.append(local)
    total,allcounts=frontier[''];assert str(total)==inv['path_count']==original['source_only']['count']==row['old_source_count']
    assert inv['forward_levels']==[{p:str(c) for p,c in level.items()} for level in expected_levels]
    assert inv['nodes']==sum(len(level) for level in expected_levels) and inv['arcs']==sum(len(a) for a in expected_arcs)
    assert inv['nodes']<=10000 and inv['arcs']<=100000
    # Backward scalar counts are checked against each recorded outgoing arc.
    for j in range(len(words)-1,-1,-1):
        b=Counter()
        for a in expected_arcs[j]:b[a['from_prefix']]+=int(inv['backward_levels'][j+1].get(a['to_prefix'],'0'))
        assert {p:str(c) for p,c in b.items()}==inv['backward_levels'][j]
    assert inv['backward_levels'][-1]=={'':'1'} and inv['backward_levels'][0]['']==str(total)
    for j,local in enumerate(expected_arcs):
        got=inv['arc_levels'][j];assert len(local)==len(got)
        for a,b in zip(local,got):
            assert a=={k:v for k,v in b.items() if k!='paths_through'}
            contribution=expected_levels[j][a['from_prefix']]*int(inv['backward_levels'][j+1].get(a['to_prefix'],'0'));assert b['paths_through']==str(contribution);arcs_checked+=1
    runs=[];word_results=[]
    for j,word in enumerate(words):
        consumed=allcounts[offsets[j]:offsets[j]+len(word)];protected=[i for i,c in enumerate(consumed) if c==0];local=[]
        for i in protected:
            if local and local[-1]['end']==i:local[-1]['end']=i+1;local[-1]['units']+=word[i]
            else:local.append(dict(word_index=j,start=i,end=i+1,units=word[i]))
        word_results.append(dict(word_index=j,units=word,consumption_counts=[str(c) for c in consumed],protected_positions=protected,runs=local,arc_path_sum=str(total)));runs+=local;positions_checked+=len(word)
    assert inv['words']==word_results and inv['runs']==runs and all(0<=c<=total for c in allcounts)
    first=word_results[0]['protected_positions'];length=next((i for i in range(len(words[0])) if i not in first),len(words[0]));prefix=words[0][:length];assert inv['mandatory_first_prefix']==prefix
    actual=embed(original['target'],runs);wrong=original['negative_definition']['target'];negative=embed(wrong,runs) if wrong is not None else None;matched=int(original['actual']['count'])>0
    category='MATCH_CORE_COMPATIBLE' if matched else 'FAIL_NO_PROTECTED_CORE' if not runs else 'FAIL_CORE_PRESERVED_BUT_RULES_FAIL' if actual['compatible'] else 'FAIL_MANDATORY_CORE_ABSENT'
    if matched:
        assert actual['compatible'];witnesses+=1
        pending=''
        for j,rid in enumerate(original['actual']['witness']['rule_ids']):
            r=lookup[rid];mask=set(range(len(pending)))|set(range(len(words[j])-len(r['u']),len(words[j])));assert not mask.intersection(word_results[j]['protected_positions']);pending=r['v']
    aok=original['target'].startswith(prefix);nok=wrong.startswith(prefix) if wrong is not None else None
    attr=dict(category=category,actual_core=actual,negative_core=negative,prefix=dict(units=prefix,length=len(prefix),actual_agrees=aok,negative_agrees=nok,negative_rejected=bool(prefix and wrong is not None and not nok),actual_agrees_but_negative_rejected=bool(prefix and aok and wrong is not None and not nok)))
    assert row['attribution']==attr
    pos=original['negative_definition']['position'];inside=bool(pos is not None and pos<len(prefix) and aok and not nok);assert row['negative_mutation_inside_agreeing_prefix']==inside
    categories[category]+=1
    if not original['identity'] and not matched:failures[category]+=1
    members=['ALL_READY','IDENTITY' if original['identity'] else 'CHANGED']
    if not original['identity']:members.append('CHANGED_MATCHED' if matched else 'CHANGED_FAILED')
    for name in members:
        c=subsets[name];c['blocks']+=1;c['nonempty_prefix']+=bool(prefix);c['negative_prefix_rejected']+=attr['prefix']['negative_rejected'];c['negative_mutation_inside_agreeing_prefix']+=inside;c['actual_prefix_disagrees']+=not aok;c['core_vacuous']+=not runs;c['core_absent']+=not actual['compatible']
    exact+=1
s=load('results/E733/v1/summary.json');assert s['categories']==dict(categories) and s['changed_failure_categories']==dict(failures) and s['subsets']=={k:dict(v) for k,v in subsets.items()}
assert exact==s['diagnosed_blocks']==526 and s['old_not_run']==8 and s['censored_blocks']==0 and failures['FAIL_MANDATORY_CORE_ABSENT']==319 and witnesses==207
assert load('results/E733/v1/scientific_tests.json')['all_complete']
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,P0='PASS',diagnosed_blocks=526,arcs_checked=arcs_checked,positions_checked=positions_checked,matching_witnesses=207,all319failures_mandatory_core_absent=True,changed_match_negatives_explained_by_prefix=subsets['CHANGED_MATCHED']['negative_prefix_rejected'],producer_helpers_imported=False,method='Forward exact pathcount/position-sum semiring independent of producer forward/backward arcproducts; all ordered embeddings separately checked',limits='Invariants of fixed supplied-form/rule relation, not generic boundary locality or historical annotation truth.')
p=Path('results/E733/v1/independent_audit.json');assert not p.exists();dump(p,out);print(out)
