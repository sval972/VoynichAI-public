from pathlib import Path
import sys,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E786_io import read,write,sha,now
decision=read('literature/notes/E786/reading_decision.json');n=decision['views'];assert type(n) is int and n in [1,25]
if n==1:assert decision['identity_admitted'] is False
paths=[]
for number in range(317,317+n):
    paths.extend([f'literature/notes/E786/view_{number}_intent.json',f'results/E786/v1/view_{number}_return.json',f'literature/notes/E786/observation_{number}.json'])
paths.append('literature/notes/E786/reading_decision.json')
write('results/E786/v1/observation_freeze.json',dict(utc=now(),views=n,single_unblinded_observer=True,external_peer_review=False,bindings={p:sha(p) for p in paths}))
print(f'{n}fixed-page observation records frozen; no reading-accuracy certification')
