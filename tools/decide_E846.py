from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E846_io as io
from tools.E846_verify import decision
io.verify();reg=io.read('data/metadata/E846_preregistration.json');records=io.read('data/metadata/E846_decision_input.json');obs=[io.read(p.relative_to(R).as_posix()) for p in sorted(io.local(io.BASE+'/observations').glob('*_observation.json'))]
value=decision(obs,records,reg);io.write(io.BASE+'/decision.json',dict(utc=io.now(),input_sha256=io.sha('data/metadata/E846_decision_input.json'),value=value));print(value['P1'])
