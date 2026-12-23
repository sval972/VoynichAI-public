"""Two annotated controls separate tag information from literal context."""
from pathlib import Path
from hashlib import sha256

ROOT=Path(__file__).resolve().parents[1]


def prepare(tag):
    base=ROOT/"results/preparation/20261123_readable_hidden"/tag
    base.mkdir(parents=True,exist_ok=False)
    vocab=["w"+c+c+"z" for c in "abcdefghijklmnop"]
    vocab.sort(key=lambda w:sha256(("E2274/pair/"+w).encode()).digest())
    rows=[]
    for i in range(2400):
        j=i%25
        entries=[("head","X")]
        if j>=len(vocab):
            entries.append(("pad","X"))
        else:
            neighbor="hub" if tag=="tag" else "u"*(2+j)
            category=("NOUN" if j%2 else "VERB") if tag=="tag" else "NOUN"
            entries.extend([(neighbor,category),(vocab[j],"ADJ" if j%2 else "ADV"),(neighbor,category)])
        rows.append("# sent_id = fixture-"+str(i+1))
        for k,(w,t) in enumerate(entries):
            rows.append("\t".join([str(k+1),w,w,t,"_","_","0","dep","_","_"]))
        rows.append("")
    raw=("\n".join(rows)+"\n").encode()
    (base/"fixture.conllu").write_bytes(raw)
    (base/"hash.txt").write_text(sha256(raw).hexdigest())


if __name__=="__main__":
    for tag in ("tag","literal"):
        prepare(tag)
