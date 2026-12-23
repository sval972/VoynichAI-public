"""Pinned derived TRAIN likelihood projection; original teacher scopes closed."""
import re
from tools.E1143_io import load,gz,sha,inputs,identity,spec,VIEWS,save

def allowed(p):
    if '..' in p.split('/') or ':' in p:return False
    if p.startswith(('data/metadata/','experiments/','reports/','logs/','src/','tools/','tests/')):return True
    if p.startswith(tuple(f'results/E{i}/' for i in (1122,1124,1128,1129,1144))):return True
    if p in ('results/E1142/manifest.json','results/E1143/manifest.json'):return True
    return bool(re.fullmatch(r'results/E1142/v1/(ZL_EVA|IT_EVA)/(fold[0-4]/(fit\.json\.gz|prediction_[0-9]+\.json\.gz)|group_[^/]+\.json)',p))

def verify(packet):
    for p,h in packet['bindings'].items():
        if not allowed(p):raise ValueError('Closed source refused '+p)
        assert sha(p)==h,p

def named(p):
    if not allowed(p):raise ValueError('Closed original teacher/cohort source')
    assert sha(p)==load('results/E1142/manifest.json')['bindings'][p],p
    return gz(p) if p.endswith('.gz') else load(p)

def fold(view,f,rows):
    sp=spec(view,f,rows);by={r['source_index']:r for r in rows};groups={};bindings=dict(sp['bindings'])
    for group,identities in sp['groups'].items():
        records=[]
        for source in identities:
            i=source['source_index'];p=f'results/E1142/v1/{view}/fold{f}/prediction_{i}.json.gz';old=named(p);r=by[i];assert all(old[k]==r[k] for k in identity(r)) and old['target_label_supplied'] is False and old['prior_A_exact']==sp['prior'];assert old['word_count_charged_by_common_law']==len(r['cuts'])+1 and old['glyphs']==len(r['stream']);assert all(old['bindings'][q]==h for q,h in sp['bindings'].items() if not q.startswith('results/E1142/'));assert all(old['bindings'][q]==h for q,h in r['bindings'].items());assert all(sha(q)==h for q,h in old['bindings'].items());bindings[p]=sha(p)
            records.append(dict(**identity(r),glyphs=old['glyphs'],K=old['word_count_charged_by_common_law'],component_logs={c:old['components'][c]['conditional_spelling_log_probability'] for c in ('A','B')},prediction_path=p,prediction_sha256=sha(p),bindings=old['bindings']))
        p=f'results/E1142/v1/{view}/group_{group}.json';baseline=named(p);assert baseline['source_indices']==[x['source_index'] for x in records] and baseline['lines']==len(records) and baseline['glyphs']==sum(x['glyphs'] for x in records) and baseline['prior_A_exact']==sp['prior'];bindings[p]=sha(p);groups[group]=dict(records=records,baseline=baseline,baseline_path=p)
    return dict(profiles=sp['profiles'],prior=sp['prior'],mu=sp['mu_exact'],groups=groups,bindings=bindings)
