"""Generate known agreement, chance and exact-ending-copy training records."""
import hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
for tag in ("agreement","flat","echo"):
    base=ROOT/"results/preparation/20261123_ending_agreement"/tag
    base.mkdir(parents=True,exist_ok=False)
    lines=[]
    for g in range(15):
        for i in range(100):
            stem="st"+chr(97+i%25)
            state=i//25%2
            ending="ab"[state]
            cue="xy"[i//50 if tag=="flat" else state]
            if tag=="echo":
                cue=ending
            feat=("Case=Nom|Number=Sing","Case=Acc|Number=Plur")[state]
            lines.extend(["# sent_id = owned-"+str(g)+"-"+str(i),
                "1\tinit\tinit\tX\t_\t_\t0\troot\t_\t_",
                "\t".join(["2","pre"+cue,"pre","ADJ","_",feat,"3","amod","_","_"]),
                "\t".join(["3",stem+ending,stem,"NOUN","_",feat,"1","dep","_","_"]),""])
    raw=("\n".join(lines)+"\n").encode()
    (base/"fixture.conllu").write_bytes(raw)
    (base/"hash.txt").write_text(hashlib.sha256(raw).hexdigest())
