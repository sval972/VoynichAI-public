from pathlib import Path
from datetime import datetime,timezone
import sys,itertools,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E598_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E598/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_lazy_inverse_option_decision'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==12
raws=['0','1','00','01','10','11'];subsets=[[raw for i,raw in enumerate(raws) if mask>>i&1] for mask in range(1,64)];configurations=[[g] for g in subsets]+[[a,b] for a,b in itertools.combinations_with_replacement(subsets,2)];profiles=dict(BASIC=[[0],[1],[2]],UNUSED=[[0],[1],[2],[0,1],[0,2],[1,0],[0,0,0]],REPEATS=[[0],[1],[2],[0,0],[0,1],[1,0],[0,0,0]],SUBSET=[[0],[0,1],[1,2],[0,0]]);models=[];questions=[]
for mode in ['BINARY','PUA_EXTRA']:
    for name,words in profiles.items():
        for index,groups in enumerate(configurations if mode=='BINARY' else configurations[:95]):
            rename={'0':'0','1':'1'} if mode=='BINARY' else {'0':'\ue300','1':'\ue301'};mapped=[[''.join(rename[c] for c in raw) for raw in g] for g in groups];alphabet=list('01') if mode=='BINARY' else ['\ue300','\ue301','\ue302'];mid='M'+str(len(models)).zfill(5);models.append(dict(model_id=mid,mode=mode,profile=name,group_configuration=index,spec=dict(plaintext_words=words,observed_option_groups=mapped,unit_inventory=[0,1,2],atom_alphabet=alphabet,max_codeword_length=2)));union=sorted({raw for g in mapped for raw in g},key=lambda raw:(len(raw),raw));constraints=[[]]+[[[word,raw]] for word in words for raw in union]
            for j in range(8):
                first=words[j%len(words)];second=words[(j+1)%len(words)] if j<4 else first;constraints.append([[first,union[j%len(union)]],[second,union[(j+2)%len(union)]]])
            for q in constraints:questions.append(dict(query_id=len(questions),model_id=mid,constraints=q))
assert len(models)==8696 and len(questions)<=p['max_questions'];dump(out/'models.json',models);dump(out/'profiles.json',profiles);savegz(out/'queries.jsonl.gz',questions);paths=[(out/s).as_posix() for s in ['models.json','profiles.json','queries.jsonl.gz','fixtures.stderr.txt']];target=Path('data/metadata/E598_input_freeze.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_option_search=True,bindings={s:sha(s) for s in paths},models=8696,questions=len(questions)));print(dict(models=8696,questions=len(questions),fixtures=12))
