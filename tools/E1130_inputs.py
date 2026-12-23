"""Derived-only E1122TRAINsource packing for physical selection; no image API."""
from tools.E1124_inputs import records,load,sha
def permitted_binding(p):
    p=p.replace('\\','/')
    return '..' not in p.split('/') and ':' not in p and (p.startswith(tuple(f'results/E{i}/' for i in (1122,1126,1129,1130))) or p in ('data/metadata/folio_split.json','data/metadata/yale_canvases.json','data/metadata/E1122_code_freeze.json','data/metadata/E1122_preregistration.json') or p.startswith(('data/metadata/E1130','experiments/','reports/','logs/','src/','tools/','tests/')))
def verify(packet):
    for p,h in packet['bindings'].items():
        if not permitted_binding(p):raise ValueError('Unregistered raw/protected/image source binding refused: '+p)
        assert sha(p)==h,p
def packed_sources(manifest):
    result={}
    for view in ('ZL_EVA','IT_EVA'):
        rows=records(view,manifest)
        for r in rows:
            r['original_prediction_sha256']=manifest['bindings'][r['original_prediction_path']]
            r['original_evaluation_sha256']=manifest['bindings'][r['original_evaluation_path']]
        result[view]=rows
    return result
