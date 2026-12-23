from pathlib import Path
from datetime import datetime,timezone
import sys,gzip,json,hashlib,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.surface_word_assignment_adapter import extract_assignment,attach_assignment
from src.statistics.positive_option_capacity_adapter import option_signature
p=load('data/metadata/E602_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E602/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_surface_word_assignment_adapter'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==7
def read(path):
    with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(line) for line in f]
old=read('results/E601/v1/cases.jsonl.gz');old_by_id={c['target_id']:c for c in old};old_results={r['target_id']:r for r in read('results/E601/v1/all_target_projections_AUDIT_DERIVED.jsonl.gz')};alphabets=load('results/E590/v1/alphabets.json');lexica=load('results/E590/v1/lexica.json');renderers={}
for source,a in alphabets.items():
    table=dict(line.split() for line in Path(source).read_text(encoding='utf-8-sig').splitlines()[4:] if line.strip());renderers[source]={a['label_to_atom'][label]:table[label] for label in a['formal_labels']}
origins=[c for c in old if c['kind'] in ['NATIVE_PRIOR_WORD_CHOICES','NATIVE_RENDERED_UD_WORD_CHOICES']];assert len(origins)==10;proposals=[];seen={}
for c in origins:
    direction=c['source_cell']['source_cell']['direction'];assignment=extract_assignment(c['positive_queries'],renderers[c['identity']['source']],direction);assert set(assignment)==set(['okaiin','otol','otaiin','okol','okaly','otaldy']);identity=dict(view=c['identity']['view'],direction=direction,word_assignment=assignment);key=json.dumps(identity,sort_keys=True,separators=(',',':'))
    if key not in seen:
        pid='P'+str(len(proposals)).zfill(2);seen[key]=pid;symbols=lexica[c['identity']['view']]['unit_symbols'];proposals.append(dict(proposal_id=pid,identity=identity,literal_proposed_words={surface:''.join(symbols[u] for u in word) for surface,word in assignment.items()},origins=[]))
    next(q for q in proposals if q['proposal_id']==seen[key])['origins'].append(dict(old_target_id=c['target_id'],model_id=c['model_id'],kind=c['kind'],old_status=old_results[c['target_id']]['status']))
cases=[];classes={}
def query_set(qs):return sorted(json.dumps(q,separators=(',',':')) for q in qs)
def add(oldcase,kind,queries,proposal=None,comparisons=None):
    sig=option_signature(oldcase['original_spec'],queries);tid='U'+str(len(cases)).zfill(4);comparison=comparisons or [];c=dict(target_id=tid,kind=kind,proposal_id=proposal,model_id=oldcase['model_id'],identity=oldcase['identity'],source_cell=oldcase['source_cell'],original_spec=oldcase['original_spec'],positive_queries=queries,auxiliary_alphabet=oldcase['auxiliary_alphabet'],original_domain=oldcase['original_domain'],auxiliary_domain=oldcase['auxiliary_domain'],canonical_signature=sig['sha256'],observed_atom_ids=sig['observed_atom_ids'],must_not_be_impossible=kind=='KNOWN_SUPPLIED_WORDS' or any(r['old_status']=='POSSIBLE' for r in comparison),source_routes_complete=oldcase['source_routes_complete'],origin_E601_target=oldcase['target_id'],prior_comparisons=comparison);cases.append(c);classes.setdefault(sig['sha256'],dict(representative_target_id=tid,members=[]))['members'].append(tid)
for c in old:
    if c['kind']=='KNOWN_SUPPLIED_WORDS':add(c,'KNOWN_SUPPLIED_WORDS',c['positive_queries'],comparisons=[dict(old_target_id=c['target_id'],old_status=old_results[c['target_id']]['status'])])
base=[c for c in old if c['kind']=='NATIVE_BASE']
for proposal in proposals:
    identity=proposal['identity'];targets=[c for c in base if c['identity']['view']==identity['view'] and c['source_cell']['source_cell']['direction']==identity['direction']];assert len(targets)==32
    for c in targets:
        qs=attach_assignment(c['identity']['observed_occurrences'],identity['word_assignment'],renderers[c['identity']['source']],identity['direction']);comparisons=[]
        for origin in proposal['origins']:
            oc=old_by_id[origin['old_target_id']]
            if oc['model_id']==c['model_id'] and oc['original_spec']==c['original_spec'] and query_set(oc['positive_queries'])==query_set(qs):comparisons.append(dict(old_target_id=oc['target_id'],old_status=old_results[oc['target_id']]['status']))
        add(c,'ROUTE_WIDE_NATIVE_ASSIGNMENT',qs,proposal['proposal_id'],comparisons)
assert len(cases)==16+32*len(proposals);savegz(out/'cases.jsonl.gz',cases);dump(out/'proposals.json',proposals);dump(out/'computation_classes.json',dict(classes=classes,targets=len(cases),classes_count=len(classes)));paths=[(out/s).as_posix() for s in ['cases.jsonl.gz','proposals.json','computation_classes.json','fixtures.stderr.txt']];target=Path('data/metadata/E602_input_freeze.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_route_wide_search=True,bindings={s:sha(s) for s in paths},origin_proposals=10,unique_proposals=len(proposals),targets=len(cases),classes=len(classes),each_proposal_cases=32));print(dict(unique_proposals=len(proposals),targets=len(cases),classes=len(classes)))
