"""TRAIN frozen fits/full-path LPs only; no protected occurrence source access."""
import re
from tools.E1149_io import load,gz,sha,inputs,fold as oldfold,VIEWS,save
def allowed(p):
    if '..' in p.split('/') or ':' in p:return False
    if p.startswith(('data/metadata/','experiments/','reports/','logs/','src/','tools/','tests/')):return True
    if p.startswith(tuple(f'results/E{i}/' for i in (1122,1124,1128,1129,1150))):return True
    if p in ('results/E1142/manifest.json','results/E1149/manifest.json','results/research_cycle10/manifest.json'):return True
    return bool(re.fullmatch(r'results/E(1142|1149)/v1/(ZL_EVA|IT_EVA)/fold[0-4]/(fit\.json\.gz|prediction_[0-9]+\.json\.gz)',p) or re.fullmatch(r'results/E1142/v1/(ZL_EVA|IT_EVA)/group_[^/]+\.json',p))
def verify(packet):
    for p,h in packet['bindings'].items():
        if not allowed(p):raise ValueError('Closed/protected record path refused '+p)
        assert sha(p)==h,p
def named(p):
    assert allowed(p) and sha(p)==load('results/E1149/manifest.json')['bindings'][p],p
    return gz(p)
def fold(view,f,rows):
    sp=oldfold(view,f,rows);p=f'results/E1149/v1/{view}/fold{f}/fit.json.gz';fit=named(p);assert fit['prior_A']==sp['prior'] and fit['mu']==sp['mu'] and fit['bindings']==sp['bindings'];sp['bias_fits']=fit['classes'];sp['bindings'][p]=sha(p);return sp
def full_tilt(view,f,index):return named(f'results/E1149/v1/{view}/fold{f}/prediction_{index}.json.gz')
