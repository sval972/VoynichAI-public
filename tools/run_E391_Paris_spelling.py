from pathlib import Path
import sys,time,gc,json,gzip,unittest
from fractions import Fraction as F
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E374_template_shapes import decide
from tools.E387_interval_reader import Evaluator
from tools.E386_sequence_graph import solve
from tools.E390_spelling_decision import decide_spelling
reg=load('data/metadata/E391_preregistration.json');verify_bindings(reg['bindings']);start=time.perf_counter();suite=unittest.TestSuite([unittest.defaultTestLoader.loadTestsFromName(s) for s in ['tests.test_E374_template_shapes','tests.test_E386_sequence_graph','tests.test_E390_spelling_decision']]);res=unittest.TextTestRunner().run(suite);assert res.wasSuccessful() and res.testsRun==34
R=Path('results/E391/v1');assert not R.exists();R.mkdir(parents=True);dump(R/'fixtures.json',dict(tests=34,failures=0,errors=0));templates={k:frozenset(v) for k,v in load('results/E385/v1/normalized_representations.json')['32']['130'].items()};labels=list(templates);summary=[];wrong=[]
for threshold in reg['thresholds']:
    source=load(f'results/E365/v1/word_t{threshold}_c8.json');mask=next(m for m in source['mask_modes'] if m['kind']=='ALL_INK');w,h=source['word_size'];pixels=mask['foreground_pixels'];assert len(set(pixels))==len(pixels) and all(type(p) is int and 0<=p<w*h for p in pixels);points=[(p%w,p//w) for p in pixels];e=Evaluator(templates,reg['grid']);read=e.read(points,reg['route_cap']);d=decide_spelling(read['graph']);dump(R/f'source_points_t{threshold}.json',dict(source=source['source'],source_sha256=source['source_sha256'],word_box=source['word_box'],word_size=source['word_size'],mask_sha256=mask['mask_sha256'],foreground_pixels=pixels,points=points,all_small_noise_and_shared_strokes_retained=True));dump(R/f'interval_graph_t{threshold}.json',dict(threshold=threshold,read=read,decision=d,supplied_reference_match=d['supported_sequence']==reg['expected_sequence'],mismatching_supported_output=d['supported_sequence'] is not None and d['supported_sequence']!=reg['expected_sequence']))
    with gzip.open(R/f'all_patterns_t{threshold}.jsonl.gz','wt',encoding='utf8',newline='\n') as f:
        for p in e.patterns:f.write(json.dumps(p,separators=(',',':'))+'\n')
    rotated={k:labels[(labels.index(k)+1)%23] for k in labels};edges=[(a,b,rotated[k] if k is not None else None) for a,b,k in read['graph']['ordered_edges']];g=solve(read['size'][0],edges,reg['route_cap']);wd=decide_spelling(g);wrong.append(dict(threshold=threshold,key_map=rotated,graph=g,decision=wd,supplied_original_match=wd['supported_sequence']==reg['expected_sequence']))
    summary.append(dict(threshold=threshold,source_foreground_pixels=len(pixels),source_nonempty_size=read['size'],intervals=len(read['intervals']),patterns=len(e.patterns),graph_routes=read['graph']['exact_route_count'],graph_status=read['graph']['status'],decision=d,supplied_reference_match=d['supported_sequence']==reg['expected_sequence'],mismatching_supported_output=d['supported_sequence'] is not None and d['supported_sequence']!=reg['expected_sequence']));dump(R/'checkpoint.json',dict(completed_thresholds=len(summary),seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap'];del e;gc.collect()
dump(R/'wrong_key_controls.json',wrong);primary=load(R/'interval_graph_t130.json')['read'];patterns={}
with gzip.open(R/'all_patterns_t130.jsonl.gz','rt',encoding='utf8') as f:
    for line in f:
        p=json.loads(line);patterns[p['id']]=p
omissions=[]
for removed in reg['removed_templates']:
    decisions={};records=[]
    for sid,p in patterns.items():
        pairs={k:v for k,v in p['scores'].items() if k!=removed};dd=decide({k:F(*v) for k,v in pairs.items()},True);decisions[sid]=dd;records.append(dict(source_pattern_id=sid,remaining_scores=pairs,decision=dd))
    with gzip.open(R/f'omission_patterns_{removed}.jsonl.gz','wt',encoding='utf8',newline='\n') as f:
        for p in records:f.write(json.dumps(p,separators=(',',':'))+'\n')
    edges=[tuple(e) for e in primary['graph']['ordered_edges'] if e[2] is None]
    for a,b,sid in primary['intervals']:
        label=decisions[sid]['accepted_label']
        if label is not None:edges.append((a,b,label))
    graph=solve(primary['size'][0],edges,reg['route_cap']);d=decide_spelling(graph);omissions.append(dict(removed_template=removed,graph=graph,decision=d));dump(R/'omission_checkpoint.json',dict(completed_omissions=len(omissions),seconds=time.perf_counter()-start));assert time.perf_counter()-start<reg['seconds_cap']
dump(R/'omission_controls.json',omissions);blank=Evaluator(templates,32).read([],reg['route_cap']);dump(R/'blank_control.json',dict(read=blank,decision=decide_spelling(blank['graph'])));primary_summary=next(s for s in summary if s['threshold']==130);pred=dict(W1='PENDING_INDEPENDENT',W2='PASS' if primary_summary['supplied_reference_match'] else 'FAIL',W3='PASS' if all(s['supplied_reference_match'] and not s['mismatching_supported_output'] for s in summary) else 'FAIL',W4='PASS' if all(o['decision']['refused'] for o in omissions) and decide_spelling(blank['graph'])['refused'] else 'FAIL',W5='PASS' if not any(w['supplied_original_match'] for w in wrong) else 'FAIL');dump(R/'summary.json',dict(thresholds=summary,omissions=len(omissions),seconds=time.perf_counter()-start));dump(R/'predictions.json',pred);assert time.perf_counter()-start<reg['seconds_cap'] and sum(p.stat().st_size for p in R.rglob('*') if p.is_file())<reg['artifact_bytes_cap'];print(dict(predictions=pred,thresholds=summary,seconds=time.perf_counter()-start))
