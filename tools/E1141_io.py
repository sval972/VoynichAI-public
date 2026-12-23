"""Original TRAIN opportunities and unchanged free shared-count generator inputs."""
from tools.E1137_io import load,gz,sha,inputs,identity,VIEWS,save
from tools.E1131_inputs import inputs as frozen_inputs

def verify(packet):
    for p,h in packet['bindings'].items():
        safe='..' not in p.split('/') and ':' not in p and (p.startswith(tuple(f'results/E{i}/' for i in (1122,1124,1128,1141))) or p.startswith(('data/metadata/','experiments/','reports/','logs/','src/','tools/','tests/')))
        if not safe:raise ValueError('Closed generation/raw/protected source path refused '+p)
        assert sha(p)==h,p

def spec(view,f,rows):
    x=frozen_inputs(view,f,rows);by={r['source_index']:r for r in rows};x['source_bindings']={r['source_index']:by[r['source_index']]['bindings'] for rs in x['groups'].values() for r in rs};return x

def seeds(vi,f,rep):return 1141000+1000000*vi+1000*f+rep,3141000+1000000*vi+1000*f+rep
