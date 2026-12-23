"""Reader-side disclosure from exactly four sealed files. No grade or secret inputs."""
from itertools import permutations
from pathlib import Path
import json
from tools import phase1_lock_calibration as c


def assignments(seen, first, alphabet):
    unused=sorted(set(alphabet)-set(seen))
    active=sorted(set(first)-set(seen))
    for images in permutations(unused,len(active)):
        yield dict(zip(active,images))


def fixture():
    for size in range(2,6):
        alphabet=list(range(size))
        for seen_count in range(size+1):
            seen=alphabet[:seen_count]
            rest=alphabet[seen_count:]
            for active_size in range(len(rest)+1):
                first=(seen+rest[:active_size])*2
                inject=[tuple(m.get(s,s) for s in first) for m in assignments(seen,first,alphabet)]
                full=[tuple(dict(zip(rest,p)).get(s,s) for s in first) for p in permutations(rest)]
                assert set(inject)==set(full) and len(inject)==len(set(inject))
                assert len(set(full.count(v) for v in inject))==1


def decision(lock,method,suffix,models):
    values={lang:c.score(c.np.asarray(rows[method][0])[suffix],models[lang][1])
            for lang,rows in lock["options"].items()}
    winner=lock["winner"][method]
    floor={lang:float(models[lang][2]) for lang in values}
    lead=None
    if winner and len(values)>1:
        lead=values[winner]-max(v for k,v in values.items() if k!=winner)
    accept=winner and values[winner]>=floor[winner] and (lead is None or lead>.05)
    return winner if accept else None,values,floor,lead


def calculate(box):
    read=lambda name:c.load(box/(name+".json"))
    models={lang:c.model(v) for lang,v in read("reference").items()}
    locks,first,calls=(read(name) for name in ("locks","first","calls"))
    assert set(locks)==set(first)==set(calls)
    rows=[]
    for handle,lock in locks.items():
        suffix=first[handle]
        unseen=sum(s not in lock["seen"] for s in suffix)
        stats=[decision(lock,j,suffix,models) for j in range(2)]
        assert [r[0] for r in stats]==calls[handle]
        changed=[0,0];total=0
        for m in assignments(lock["seen"],suffix,range(26)):
            total+=1
            alternate=[m.get(s,s) for s in suffix]
            for j in range(2):
                changed[j]+=decision(lock,j,alternate,models)[0]!=calls[handle][j]
        for j,(call,values,floor,lead) in enumerate(stats):
            rows.append(dict(handle=handle,method=("trigram","frequency")[j],call=call,scores=values,
                             floor=floor,lead=lead,unseen_positions=unseen,changed=changed[j],assignments=total))
    return rows


def write(box,destination):
    assert not destination.resolve().is_relative_to(box.resolve())
    fixture()
    rows=calculate(box)
    with destination.open("x",encoding="ascii") as f:json.dump(rows,f,sort_keys=True)
    return rows


if __name__=="__main__":
    rows=write(c.BOX,c.OUT/"practice_completion_sensitivity.json")
    # The archive numbers trials from zero internally. Identify the published refused correct-only case by call.
    selected=[r for r in rows if r["method"]=="trigram" and r["handle"] in
              {c.key(["query","Sallust",i,"correct_only"])[:24] for i in range(4)} and r["call"] is None]
    assert len(rows)==80 and len(selected)==1 and selected[0]["changed"]>0
    print(len(rows),"calls checked;",sum(r["changed"]>0 for r in rows),"sensitive;",
          selected[0]["changed"],"/",selected[0]["assignments"],"for the refused Sallust offer")
