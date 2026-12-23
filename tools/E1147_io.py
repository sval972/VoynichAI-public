"""Reuse certified TRAIN likelihood projection, no original metadata or pixels."""
from tools.E1144_io import load,gz,sha,inputs,fold,VIEWS,save
import re
def allowed(p):
    if '..' in p.split('/') or ':' in p:return False
    if p.startswith(('data/metadata/','experiments/','reports/','logs/','src/','tools/','tests/')):return True
    if p.startswith(tuple(f'results/E{i}/' for i in (1122,1124,1128,1129,1147))):return True
    if p in ('results/E1142/manifest.json','results/E1144/v1/complete.json','results/E1144/audit.json'):return True
    return bool(re.fullmatch(r'results/E1142/v1/(ZL_EVA|IT_EVA)/(fold[0-4]/(fit\.json\.gz|prediction_[0-9]+\.json\.gz)|group_[^/]+\.json)',p))
def verify(packet):
    for p,h in packet['bindings'].items():
        if not allowed(p):raise ValueError('Closed/protected source refused '+p)
        assert sha(p)==h,p
