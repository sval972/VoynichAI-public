"""Old evaluated TRAIN LPs/profiles plus verified original GLOBAL parameters."""
import re
from tools.E1144_io import load,gz,sha,inputs,fold as oldfold,VIEWS,save
def allowed(p):
    if '..' in p.split('/') or ':' in p:return False
    if p.startswith(('data/metadata/','experiments/','reports/','logs/','src/','tools/','tests/')):return True
    if p.startswith(tuple(f'results/E{i}/' for i in (1122,1124,1128,1129,1149))):return True
    if p=='results/E1142/manifest.json':return True
    return bool(re.fullmatch(r'results/E1142/v1/(ZL_EVA|IT_EVA)/(fold[0-4]/(fit\.json\.gz|prediction_[0-9]+\.json\.gz)|group_[^/]+\.json)',p))
def verify(packet):
    for p,h in packet['bindings'].items():
        if not allowed(p):raise ValueError('Closed/protected/source-rule path refused '+p)
        assert sha(p)==h,p
def fold(view,f,rows):
    sp=oldfold(view,f,rows);p=f'results/E1124/v1/{view}/model_fold{f}.json.gz';assert sha(p)==sp['bindings'][p];sp['global_snapshot']=gz(p)['model']['lm'];return sp
