"""Restricted E026 generator on invented starts; no manuscript or tournament inputs."""
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from random import Random
import json
import os
import re
import subprocess
import time
from tools.phase1_fit_rehearsal import profile, measure, choose

ROOT=Path.cwd()
AREA=ROOT/"tmp/phase1_invented_stocks"
RESULT=ROOT/"results/preparation/phase1/invented_stock_scope.json"
TAILS="ey ody al or eeedy ain ol ar eey edy ainr oey eear eol air es om am og ag aiiin eer y dy eor".split()
HEADS="ktpfktpfktp"
CASES=[("ref",0,701+i) for i in range(12)]+[("cal",0,741+i) for i in range(6)]+[
       ("query",stock,781+i) for stock in range(4) for i in range(4)]
VALIDATOR="""import de.voynich.text.GlyphGroup;
import de.voynich.text.util.Config;
public class StockCheck {
  public static void main(String[] args) {
    Config config=new Config();
    for (String word:args)
      if (config.canFollow.isValid(new GlyphGroup(word,GlyphGroup.GENERATE_TYPE.INITIAL)))
        System.out.println("LEGAL "+word);
  }
}"""


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def checked_tools():
    manifest=json.loads(Path("results/E026/v1/manifest.json").read_bytes())
    cmd=next(x["command"][:] for x in manifest["processes"] if x["name"]=="primary_19")
    classes=Path(cmd[cmd.index("-cp")+1])
    assert set(classes.rglob("*.class"))=={ROOT/p for p in manifest["artifacts"]
                if p.startswith("data/processed/E026/v1/primary/classes/")}
    for p in classes.rglob("*.class"):
        assert digest(p)==manifest["artifacts"][p.relative_to(ROOT).as_posix()]
    javac=next(p for p in manifest["toolchain"] if p.endswith("javac.exe"))
    for p in map(Path,[cmd[0],javac]):
        assert digest(p)==manifest["toolchain"][p.as_posix()]
    path=Path("results/E026/v1/primary_19/conf.properties")
    assert digest(path)==manifest["artifacts"][path.as_posix()]
    # Strip the entire original value before the template is usable.
    template,n=re.subn(rb"(?m)^text\.initial_line=[^\r\n]*",b"text.initial_line=INVENTED",path.read_bytes())
    assert n==1
    return cmd,classes,javac,template.decode()


def settings(template,words,seed):
    for name,value in (("text.initial_line"," ".join(words)),("method.random.pseudo.seed",seed),("text.lines_to_create",66)):
        template,n=re.subn(r"(?m)^"+re.escape(name)+r"=[^\r\n]*",name+"="+str(value),template)
        assert n==1
    return template


def stocks(cmd,classes,javac,template):
    directory=AREA/"validator";directory.mkdir()
    (directory/"conf.properties").write_bytes(settings(template,["key"]*11,701).encode())
    code=directory/"StockCheck.java";code.write_text(VALIDATOR,encoding="ascii")
    subprocess.run([javac,"-cp",classes,"-d",directory,code],capture_output=True,check=True,timeout=20)
    all_words=[h+t for h in "ktpf" for t in TAILS]
    command=cmd[:]
    command[command.index("-cp")+1]=str(classes)+os.pathsep+str(directory)
    command[-1]="StockCheck"
    data=subprocess.run(command+all_words,cwd=directory,capture_output=True,check=True,timeout=10).stdout.decode()
    legal={line[6:] for line in data.splitlines() if line.startswith("LEGAL ")}
    tails=[t for t in TAILS if all(h+t in legal for h in HEADS)][:11]
    assert len(tails)==len(set(tails))==11
    lines=[[HEADS[(j+i)%11]+tail for j,tail in enumerate(tails)] for i in range(4)]
    assert all(set(ws)<=legal and len(set(ws))==11 and list(map(len,ws))==list(map(len,lines[0]))
               and Counter("".join(ws))==Counter("".join(lines[0])) for ws in lines)
    return lines


def permute_words(words,seed):
    rng=Random(seed);pools=defaultdict(list)
    for w in words:pools[len(w)].append(w)
    for vs in pools.values():rng.shuffle(vs)
    result=[pools[len(w)].pop() for w in words]
    assert list(map(len,words))==list(map(len,result)) and Counter(words)==Counter(result)
    return result


def grade(panels,late):
    bank={};bands={}
    for family in ("generator","permuted"):
        model={"fixed":[panels[c,late,family] for c in CASES if c[0]=="ref"]}
        matched=[measure(panels[c,late,family],model) for c in CASES if c[0]=="cal"]
        bank[family]=model
        bands[family]=max(m[1] for m in matched)+.02 if None not in matched else None
    rows=[]
    for c in CASES:
        if c[0]!="query":continue
        for family in bank:
            ds={f:measure(panels[c,late,family],m) for f,m in bank.items()}
            supported=None not in ds.values() and None not in bands.values()
            call=choose(ds,bands) if supported else None
            rows.append(dict(stock=c[1],seed=c[2],truth=family,call=call,supported=supported))
    return rows,bands


def main():
    began=time.monotonic()
    AREA.mkdir(exist_ok=False)
    cmd,classes,javac,template=checked_tools()
    cmd[cmd.index("-Xmx256m")]="-Xmx128m"
    lines=stocks(cmd,classes,javac,template)
    panels={};renamed={};receipts=[]
    alphabet="abcdefghijklmnopqrstuvwxyz";rename=str.maketrans(alphabet,alphabet[7:]+alphabet[:7])
    for case in CASES:
        stage,stock,seed=case
        d=AREA/f"{stage}_{stock}_{seed}"
        d.mkdir();(d/"generate").mkdir()
        (d/"conf.properties").write_bytes(settings(template,lines[stock],seed).encode())
        start=time.monotonic()
        try:
            process=subprocess.run(cmd,cwd=d,capture_output=True,timeout=10)
            for k,b in (("stdout",process.stdout),("stderr",process.stderr)):(d/k).write_bytes(b)
            outcome=process.returncode
        except subprocess.TimeoutExpired:
            outcome="timeout"
        path=d/"generate/generated_text.txt"
        rendered=[s.split() for s in path.read_text(encoding="utf8").splitlines() if s.strip() and not s.startswith("#")] if outcome==0 else []
        tokens=[w for ws in rendered[1:] for w in ws]
        ok=len(rendered)==66 and len(tokens)>=256
        for late in (False,True):
            ws=tokens[-128:] if late else tokens[:128]
            for family in ("generator","permuted"):
                own=ws if family=="generator" else permute_words(ws,f"stock-rival/{stage}/{stock}/{seed}/{late}")
                panels[case,late,family]=profile(own) if ok else None
                renamed[case,late,family]=profile([w.translate(rename) for w in own]) if ok else None
        receipts.append(dict(case=case,exit=outcome,seconds=time.monotonic()-start,generated_words=len(tokens),supported=ok,
                             raw_sha256=digest(path) if path.exists() else None,config_sha256=digest(d/"conf.properties")))
        assert time.monotonic()-began<240
        assert sum(p.stat().st_size for p in AREA.rglob("*") if p.is_file())<=20*1024**2
    decisions={}
    for late in (False,True):
        rows,bands=grade(panels,late)
        assert rows==grade(renamed,late)[0]
        counts=defaultdict(Counter)
        for r in rows:
            status="unsupported" if not r["supported"] else ("abstain" if r["call"] is None else
                ("correct" if r["call"]==r["truth"] else "wrong"))
            counts[f"{r['stock']}/{r['truth']}"][status]+=1
        decisions["late" if late else "early"]=dict(rows=rows,counts=counts,bands=bands)
    result=dict(stocks=lines,receipts=receipts,decisions=decisions,elapsed=time.monotonic()-began,
                bytes=sum(p.stat().st_size for p in AREA.rglob("*") if p.is_file()))
    with RESULT.open("xb") as out:out.write((json.dumps(result,sort_keys=True,indent=2)+"\n").encode())
    print({k:v["counts"] for k,v in decisions.items()})


if __name__=="__main__":
    main()
