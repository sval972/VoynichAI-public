"""Independent claim/result/geometry audit, not a historical archive rerun."""
from pathlib import Path
from datetime import datetime,timezone
import sys,json,gzip,re,hashlib,xml.etree.ElementTree as ET
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
for name in ['preregistration','build_code_freeze','output_freeze','audit_code_freeze','audit_code_freeze_v2']:verify_bindings(load('data/metadata/E742_'+name+'.json')['bindings'])
check_guard('E742_V015_BUILD');cfg=load('data/metadata/E742_preregistration.json');root=Path.cwd();paper=Path('papers/component_cipher_controls/v0.15');old=load('results/E706/v1/claims.json');allclaims=load('results/E742/v1/claims.json');new=load('results/E742/v1/new_claims.json')
def read(path):
    if str(path).endswith('.gz'):
        with gzip.open(path,'rt',encoding='utf8') as f:return [json.loads(line) for line in f]
    return json.loads(Path(path).read_text(encoding='utf8'))
def lookup(obj,path):
    for step in path:obj=obj[step]
    return obj
assert len(old)==1204 and len(new)==47 and len(allclaims)==1251 and allclaims[:1204]==old and allclaims[1204:]==new
assert len({r['id'] for r in allclaims})==1251 and [r['id'] for r in new]==['C'+str(i) for i in range(1205,1252)] and len({r['label'] for r in new})==47
for r,spec in zip(new,cfg['claims']):
    assert {k:r[k] for k in spec}==spec and r['source_sha256']==sha(r['source']);obj=read(r['source'])
    if spec['operation']=='count_positive_filtered':
        chosen=[]
        for item in obj:
            if all(item.get(field)==value for field,value in spec['filters'].items()):chosen.append(item)
        assert len(chosen)==526;value=len([item for item in chosen if int(lookup(item,spec['path']))!=0])
    else:
        value=lookup(obj,spec['path'])
        if spec['operation']=='integer_string':assert re.fullmatch('[0-9]+',value);value=int(value)
    assert type(value) is int and value==r['value']==spec['expected']
for oldpath,newname in [('results/E706/v1/claims.json','inherited_claims_v014.json'),('papers/component_cipher_controls/v0.14/manuscript.md','earlier_addendum_v014.md'),('papers/component_cipher_controls/v0.14/derived_displays.json','derived_displays.json')]:assert Path(oldpath).read_bytes()==(paper/newname).read_bytes()
prefix=Path('papers/component_cipher_controls/v0.14/claim_table.md').read_bytes();assert (paper/'claim_table.md').read_bytes().startswith(prefix)
t=(paper/'manuscript.md').read_text(encoding='utf8');byid={r['id']:r for r in new};matches=re.findall(r'([0-9][0-9,]*) \((C[0-9]+)\)',t);assert {cid for value,cid in matches}==set(byid)
for value,cid in matches:assert value==format(byid[cid]['value'],',')
assert re.findall(r'[0-9][0-9,]* \(C[0-9]+\)',t)==re.findall(r'[0-9][0-9,]* \(C[0-9]+\)',(paper/'manuscript_pre_spacing.md').read_text(encoding='utf8'))
assert '{{' not in t
orig=read('results/E732/v1/block_consistency.jsonl.gz');ready={(r['case'],r['block_ordinal']):r for r in orig if r['disposition']=='READY'};queries=read('results/E734/v1/inverse_queries.jsonl.gz');scoped=[q for q in queries if q.get('scope')];assert len(scoped)==2104
qdict={}
for q in scoped:
    key=q['case'],q['block_ordinal'],q['scope'],q['target_kind'];assert key not in qdict;qdict[key]=q
joined=[]
for key,r in sorted(ready.items()):
    row=dict(case=key[0],block_ordinal=key[1],fixed_actual=int(r['actual']['count'])!=0,fixed_negative=int(r['negative']['count'])!=0)
    for scope,tag in [('LOCAL_TYPES_ORACLE','local'),('EXPOSED_TRAIN_TYPES_ORACLE','global')]:
        for kind,label in [('ACTUAL','actual'),('FROZEN_NEGATIVE','negative')]:
            q=qdict[key+(scope,kind)];assert q['target']==(r['target'] if kind=='ACTUAL' else r['negative_definition']['target']) and q['old_provider_sequence_count']==r['actual' if kind=='ACTUAL' else 'negative']['count'] and q['status']=='EXACT';row[tag+'_'+label]=int(q['result']['count'])!=0
    assert row['fixed_actual']<=row['local_actual']<=row['global_actual'] and row['fixed_negative']<=row['local_negative']<=row['global_negative'];joined.append(row)
assert joined==load('results/E742/v1/common_population_join.json')['records'] and len(joined)==526
plot=load(paper/'compatibility_plot_data.json');assert plot['population']==526 and len(plot['rows'])==6
for row in plot['rows']:
    tag=['fixed','local','global'][row['stage']];assert row['count']==sum(r[tag+'_'+row['kind']] for r in joined)==byid[row['claim_id']]['value']
assert [r['count'] for r in plot['rows']]==[207,0,208,2,247,47]
# Read bar heights from SVG vector geometry, independently of the plotting API.
svg=ET.parse(paper/'compatibility_counts.svg');parents={c:p for p in svg.iter() for c in p};ns={'s':'http://www.w3.org/2000/svg'}
def point_values(path):return [float(x) for x in re.findall(r'-?\d+(?:\.\d+)?',path.attrib['d'])]
def in_legend(node):
    while node in parents:
        node=parents[node]
        if node.attrib.get('id','').startswith('legend_'):return True
    return False
ticks={g.attrib['id']:g for g in svg.findall('.//s:g',ns) if g.attrib.get('id','') in ('ytick_1','ytick_2')}
ys=[]
for name in ('ytick_1','ytick_2'):
    g=ticks[name];paths=[p for p in g.findall('.//s:path',ns) if p.attrib.get('d','').lstrip().startswith('M ')];coords=point_values(paths[0]);ys.append(coords[1])
y0,y100=ys;scale=(y0-y100)/100;assert scale>0
bars=[]
for p in svg.findall('.//s:path',ns):
    style=p.attrib.get('style','');color=next((c for c in ('#33658a','#d88432') if 'fill: '+c in style),None)
    if color is None or in_legend(p):continue
    v=point_values(p);assert len(v)==8;xs=v[::2];yy=v[1::2];assert len(set(xs))==2;count=(max(yy)-min(yy))/scale;assert abs(max(yy)-y0)<1e-5
    bars.append((sum(xs)/4,color,round(count)));assert abs(count-round(count))<1e-4
assert len(bars)==6 and [v[2] for v in sorted(bars)]==[207,0,208,2,247,47]
links=0
for md in paper.glob('*.md'):
    for target in re.findall(r'\]\(([^)]+)\)',md.read_text(encoding='utf8')):
        if target.startswith(('http:','https:','mailto:','#')):continue
        dest=(md.parent/target.split('#')[0]).resolve();assert dest.is_file(),(md,target);links+=1
for phrase in ['Exact solution counts are NULL','lower bound','transductive','not translation accuracy','not an external researcher','source word annotations are uncertain','No novelty claim','## Plain-language explanation','No paper has been submitted']:
    assert phrase in t,phrase
summary=load('results/E742/v1/summary.json');assert summary['total_claims']==1251 and summary['new_claims']==47 and summary['no_new_experiment']
out=dict(utc=datetime.now(timezone.utc).isoformat(),all_complete=True,inherited_claims=1204,new_claims=47,total_claims=1251,new_display_instances=len(matches),common_population_case_joins=526,plot_points_checked=6,SVG_bar_heights_independently_checked=6,local_links_checked=links,inherited_ledger_table_prefix_and_displays_unchanged=True,all_new_frozen_sources_and_contexts_checked=True,original_v014_preserved=True,no_new_experiment=True,no_protected_corpus_open=True,external_review=False,novelty_or_decipherment_claim=False,fresh_all_historical_source_byte_check=False,v1_identifier_coercion_failure_preserved=True)
p=Path('results/E742/v1/independent_audit.json');assert not p.exists();dump(p,out)
(paper/'readiness_audited.md').write_text('Internal v0.15 selected-claim, population-join, SVG geometry and local-link audit passes. No submission/publication. Novelty, source redistribution rights, human authorship/responsibility and external review remain unresolved. This is not a decipherment.\n',encoding='utf8')
print(out)
