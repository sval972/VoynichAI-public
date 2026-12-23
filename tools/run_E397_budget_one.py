from pathlib import Path
import sys,time,json,gzip,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E396_bounded_layered_rendering import decode
from tools.E397_source_frame import source_frame,retains_source_truth
reg=load('data/metadata/E397_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter();suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromName(k) for k in ['tests.test_E397_source_frame','tests.test_E396_bounded_layered_rendering','tests.test_E397_independent_graph_audit']]);r=unittest.TextTestRunner().run(suite);assert r.wasSuccessful() and r.testsRun==28
R=Path('results/E397/v1');assert not R.exists();R.mkdir(parents=True);dump(R/'fixtures.json',dict(tests=28,failures=0,errors=0));key=load('results/E395/v1/source_key.json')['templates'];labels=list(key);variants=load('results/E395/v1/pixel_variants.json');count=0
with gzip.open('results/E393/cases/cases.jsonl.gz','rt',encoding='utf8') as f:cases=[json.loads(s) for s in f]
def store(name,points,templates):
    global count
    d=decode(points,templates,reg['gaps'],reg['budget'],reg['route_cap'],reg['state_cap']);dump(R/(name+'.json'),d);count+=1;dump(R/'checkpoint.json',dict(controls=count,seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap'];return d
def units(d):
    out=[]
    for path in d['retained_routes']:
        u=[]
        for ei in path:
            c=d['candidates'][d['edges'][ei][2]];part=key[c['label']];ox=min(p[0] for p in part);oy=min(p[1] for p in part);u.append(dict(label=c['label'],points=sorted([[x-ox+c['start'],y-oy] for x,y in part])))
        out.append(u)
    return out
positive=[];edited=[];omissions=[];wrong=[]
for c in cases:
    d=store(c['id']+'_positive',c['points'],key);frame=source_frame(c['layers'],c['points']);truth=retains_source_truth(units(d),c['supplied_sequence'],frame['source_layers_in_observed_frame']);positive.append(dict(case=c['id'],supported_sequence=d['supported_sequence'],reason=d['reason'],status=d['status'],exact_renderings=d['exact_rendering_count'],correct=d['supported_sequence']==c['supplied_sequence'],wrong=d['supported_sequence'] is not None and d['supported_sequence']!=c['supplied_sequence'],frame=frame,source_truth_retained=truth,source_truth_evaluation_complete=d['retained_sequences_exhaustive']))
    rotated={k:labels[(labels.index(k)+1)%23] for k in labels};seqs=sorted({tuple(rotated[k] for k in seq) for seq in d['retained_sequences']});supported=list(seqs[0]) if d['status']=='COMPLETE' and len(seqs)==1 and seqs[0] else None;wrong.append(dict(case=c['id'],key_map=rotated,renamed_sequences=[list(s) for s in seqs],supported_sequence=supported,original_match=supported==c['supplied_sequence']))
    for removed in c['supplied_sequence']:
        dd=store(c['id']+'_omit_'+removed,c['points'],{k:v for k,v in key.items() if k!=removed});omissions.append(dict(case=c['id'],removed_template=removed,reason=dd['reason'],status=dd['status'],supported_sequence=dd['supported_sequence'],refused=dd['refused']))
    for v in [v for v in variants if v['case']==c['id']]:
        dd=store(c['id']+'_'+v['kind'],v['points'],key);frame=source_frame(c['layers'],v['points']);truth=retains_source_truth(units(dd),c['supplied_sequence'],frame['source_layers_in_observed_frame']);edited.append(dict(case=c['id'],kind=v['kind'],edited_pixel=v['edited_pixel'],points=v['points'],supported_sequence=dd['supported_sequence'],reason=dd['reason'],status=dd['status'],exact_renderings=dd['exact_rendering_count'],correct=dd['supported_sequence']==c['supplied_sequence'],wrong=dd['supported_sequence'] is not None and dd['supported_sequence']!=c['supplied_sequence'],frame=frame,source_truth_retained=truth,source_truth_evaluation_complete=dd['retained_sequences_exhaustive']))
alias=store('alias_source_a',key['a'],{k:key['a'] for k in labels});blank=store('blank',[],key);dump(R/'positive_controls.json',positive);dump(R/'edited_controls.json',edited);dump(R/'omission_controls.json',omissions);dump(R/'wrong_key_controls.json',wrong)
pred=dict(B1='PENDING_INDEPENDENT',B2='PASS' if sum(p['correct'] for p in positive)>=reg['positive_gate'] and not any(p['wrong'] for p in positive) else 'FAIL',B3='PASS' if all(p['source_truth_retained'] and p['source_truth_evaluation_complete'] for p in positive) else 'FAIL',B4='PASS' if sum(p['correct'] for p in edited)>=reg['edited_gate'] and not any(p['wrong'] for p in edited) else 'FAIL',B5='PASS' if all(p['source_truth_retained'] and p['source_truth_evaluation_complete'] for p in edited if p['frame']['declared_geometry_eligible']) else 'FAIL',B6='PASS' if all(p['refused'] for p in omissions) else 'FAIL',B7='PASS' if alias['refused'] and blank['refused'] and not any(p['original_match'] for p in wrong) else 'FAIL');dump(R/'predictions.json',pred);dump(R/'summary.json',dict(positive_correct=sum(p['correct'] for p in positive),positive_wrong=sum(p['wrong'] for p in positive),edited_correct=sum(p['correct'] for p in edited),edited_wrong=sum(p['wrong'] for p in edited),edited_refused=sum(p['supported_sequence'] is None for p in edited),edited_geometry_eligible=sum(p['frame']['declared_geometry_eligible'] for p in edited),full_control_graphs=count,seconds=time.perf_counter()-start));assert count==347 and sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<reg['artifact_bytes_cap'];print(dict(predictions=pred,positive_correct=sum(p['correct'] for p in positive),edited_correct=sum(p['correct'] for p in edited),seconds=time.perf_counter()-start))
