from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
import sys,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha,readgz,savegz
from tools.E273_control_spec import summarize,encode
from src.statistics.historical_pair_ambiguity import pair_counts,lookup,oracle_bound,diagnosis

o=Path('results/E273/v1');reg=load('data/metadata/E273_preregistration.json');begin=time.perf_counter()
for p,h in {**reg['code'],**reg['inputs'],reg['protocol']:reg['sha256']}.items():assert sha(p)==h
assert not (o/'summary.json').exists();source=readgz('data/processed/E013/v1/aligned_records.jsonl.gz');models=[r for r in readgz('results/E267/v1/fold_models.jsonl.gz') if r['variant']=='FULL_POSITION'];cases=readgz('results/E272/v1/case_records.jsonl.gz');vectors=readgz('results/E272/v1/observation_vectors.jsonl.gz');eligible=sorted({i for mr in models for i in mr['target_source_indices']});assert len(eligible)==59158 and len(cases)==500 and all(r['status']=='COMPLETE' for r in cases)
full=pair_counts(source[i] for i in eligible);fulloracle=oracle_bound(full);sample=defaultdict(Counter)
for c in cases:sample[(c['fold'],c['original_reference']['facs'])][c['original_reference']['dipl']]+=1
sampleoracle=oracle_bound(sample);references=defaultdict(lambda:defaultdict(list))
for i in eligible:references[source[i]['facs']][source[i]['dipl']].append(i)
collisions=[dict(surface=raw,alternatives=[dict(canonical=w,count=n,source_indices=references[raw][w]) for w,n in sorted(row.items())]) for raw,row in sorted(full.items()) if len(row)>=2];savegz(o/'full_corpus_collision_records.jsonl.gz',collisions);savegz(o/'full_corpus_pair_counts.jsonl.gz',[dict(surface=raw,alternatives=[dict(canonical=w,count=n) for w,n in sorted(row.items())]) for raw,row in sorted(full.items())])
out=[];foldtables=[]
for mr in models:
    held=mr['fold'];table=pair_counts(source[i] for i in mr['fitting_source_indices']);alphabet=set(''.join(r for row in table.values() for r in row));markers={tuple(e) for e in mr['model']['markers']};foldtables.append(dict(fold=held,raw_rows=[dict(surface=raw,alternatives=[dict(canonical=w,count=n) for w,n in sorted(row.items())]) for raw,row in sorted(table.items())]))
    for case in cases:
        if case['fold']!=held:continue
        r=case['original_reference'];raw=r['facs'];true=r['dipl'];l=lookup(table,raw);l['exact_mode']=l['mode']==true;vector=vectors[case['observation_index']]['candidates'];ds={}
        for key,a in case['analyses'].items():
            channel,prior=key.split('/');d=diagnosis(a,true,table,raw,vector,channel,prior);d['absent_candidate_reason']=None if a['truth']['positive_candidate'] else 'SOURCE_ALPHABET_GAP' if any(c not in alphabet for c in true) else 'NO_CHANNEL_PREIMAGE';ds[key]=encode(d)
            if d['ratios'] is not None:assert d['ratios']['mode_to_true_joint']==F(*a['max_word_posterior'])/F(*a['truth']['posterior'])
        missing=[('MARKED',s['dipl']['text'],s['facs']['text']) for s in r['spans'] if ('MARKED',s['dipl']['text'],s['facs']['text']) not in markers];literaloutside=sorted({c for chunk in r['outside_chunks'] for c in chunk if c not in alphabet});out.append(encode(dict(target_index=case['target_index'],fold=held,source_index=case['source_index'],original_reference=r,changed=case['changed'],RAW_LOOKUP=l,model_diagnostics=ds,source_annotation_missing_marked_actions=missing,source_annotation_outside_literal_alphabet=literaloutside,annotated_path_known=not missing and not literaloutside)))
    savegz(o/'diagnostic_progress.jsonl.gz',out);print(dict(fold=held,cases=len(out),seconds=time.perf_counter()-begin),flush=True)
    if time.perf_counter()-begin>900:dump(o/'incomplete.json',dict(gates_not_scored=True,cases=len(out)));sys.exit(2)
assert len(out)==500;savegz(o/'fold_pair_tables.jsonl.gz',foldtables);savegz(o/'diagnostic_records.jsonl.gz',out);dump(o/'summary.json',summarize(out,fulloracle,sampleoracle));dump(o/'execution.json',dict(seconds=time.perf_counter()-begin));print(load(o/'summary.json')['predictions'])
