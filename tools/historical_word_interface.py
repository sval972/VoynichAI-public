"""Prove the historical challenge's input/output interface using artificial vocabulary only."""
import json
import subprocess
import sys
from pathlib import Path
from seabor_calibration import digest
from historical_word_challenge import validate

def demo():
    panel=digest("fixture-panel")
    lists={}
    for k in range(6):
        label=digest("fixture-list",k)
        phases={}
        for phase,words in (("fit",["a","ab","bbb","bcde","cd","ace","abd","acaa","db","ece","aab"]),
                            ("held",["ba","da","aabc","be","ada","ddba","cbdb"])):
            phases[phase]={digest("fixture-word",k,phase,i):[digest("fixture-sign",k,c) for c in w]
                           for i,w in enumerate(words)}
        lists[label]=phases
    return {panel:{"query":next(iter(lists)), "lists":lists}}


def run(payload):
    code_dir=Path(__file__).resolve().parent
    loader="import sys; sys.path.insert(0,sys.argv[1]); import historical_word_challenge as m; m.run_blind()"
    return subprocess.run([sys.executable,"-I","-B","-S","-c",loader,str(code_dir)],input=json.dumps(payload).encode(),
                          capture_output=True,check=False)


if __name__=="__main__":
    synthetic=demo()
    batch=run(synthetic)
    assert batch.returncode==0,batch.stderr.decode()
    values=json.loads(batch.stdout)
    for panel in values.values():
        for record in panel.values():
            assert record["full"]["loss"]==0 and None not in record["full"]["choices"].values()
    next(iter(synthetic.values()))["answer"]="fictional"
    bad=run(synthetic)
    assert bad.returncode!=0 and not bad.stdout and b"metadata" in bad.stderr
    print("Five artificial seven-word recodings matched; extraneous answer field refused before fitting.")
