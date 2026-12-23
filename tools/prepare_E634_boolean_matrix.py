from pathlib import Path
import sys,time,io,unittest,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E626_independent_literals import read
from src.statistics.positive_option_capacity_adapter import option_signature
p=load('data/metadata/E634_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E634/v1');out.mkdir(parents=True,exist_ok=False);start=time.monotonic();stream=io.StringIO();tr=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromNames(p['test_modules']));(out/'fixtures.txt').write_text(stream.getvalue(),encoding='utf8');assert tr.wasSuccessful() and tr.testsRun==21
packs={18:load('results/E622/v1/NATIVE/models.json'),42:load('results/E631/v1/models.json')};cases=[];classes=[];byidentity={}
for kind in ['KNOWN_BLIND_BASE','NATIVE_ROUTE_UNION']:
    for sample in [18,42]:
        for m in packs[sample]:
            if m['kind']!=kind:continue
            mid=m['model_id'];caseid='S'+str(sample)+'_'+mid;stage='E632' if sample==42 else 'E625' if kind=='KNOWN_BLIND_BASE' else 'E626';path='results/'+stage+'/v1/cases/'+mid+'.jsonl.gz';source,=read(path);t=source['tables'];assert t['status']=='COMPLETE' and not t['original_capacity_impossible'] and all(g['status']=='COMPLETE' for g in t['tables']);s=m['spec'];sig=option_signature(s,[]);assert sig is not None;identity=(kind,sample,sig['sha256'])
            if identity not in byidentity:
                cid='C'+str(len(classes)).zfill(3);byidentity[identity]=cid;classes.append(dict(class_id=cid,kind=kind,sample_groups=sample,representative_case_id=caseid,members=[],signature=sig['sha256'],payload=sig['payload'],spec=s,groups=[[r['bindings'] for r in g['rows']] for g in t['tables']]))
            cid=byidentity[identity];classes[int(cid[1:])]['members'].append(caseid);cases.append(dict(case_id=caseid,model_id=mid,kind=kind,sample_groups=sample,class_id=cid,source_table_path=path,spec=s,source=m['source'],view=m['view'],direction=m['direction'],old_model_ids=m['old_model_ids']))
assert len(cases)==64 and len({c['case_id'] for c in cases})==64 and len(classes)<=64;savegz(out/'cases_without_answers.jsonl.gz',cases);savegz(out/'classes_without_answers.jsonl.gz',classes);dump(out/'preparation.json',dict(status='READY',cases=64,classes=len(classes),fixtures=21,classes_by_kind_and_sample={kind:{str(sample):sum(c['kind']==kind and c['sample_groups']==sample for c in classes) for sample in [18,42]} for kind in ['KNOWN_BLIND_BASE','NATIVE_ROUTE_UNION']},no_baseline_answers_or_teacher_keys_in_search_pack=True,seconds=time.monotonic()-start));assert time.monotonic()-start<600
