"""Observe the original two books per E042 table policy. Verify bytes before analysis."""
import json
import os
import subprocess
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from statistics import median
from unittest.mock import patch

from tools import analyze_terminal_trace as archived
from tools.run_terminal_trace import J, ROOT, TAG, HELPER, RUNNER

TMP = ROOT/"tmp/local-budget-replay"
OUT = ROOT/"results/feasibility/local_budget_proxy.json"
V41,V42 = [ROOT/f"results/E{n}/v1" for n in ("041","042")]


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def load(path):
    return json.loads(path.read_bytes())


def run(command,cwd):
    env = {k:v for k,v in os.environ.items() if k not in
           {"JAVA_TOOL_OPTIONS","_JAVA_OPTIONS","JDK_JAVA_OPTIONS","CLASSPATH"}}
    env["TMP"] = env["TEMP"] = str(TMP)
    subprocess.run(command,cwd=cwd,env=env,check=True,timeout=60,capture_output=True)


def traces(variant,m):
    if variant=="BASE":
        return [V41/f"traced{s}/trace.tsv" for s in (19,55)]
    src = TMP/variant/"src"
    classes = TMP/variant/"classes"
    classes.mkdir(parents=True,exist_ok=True)
    units = []
    for rec in m["sources"][variant]:
        path = ROOT/rec["adapted"]
        assert digest(path)==rec["adapted_sha256"]
        dest = src/path.relative_to(ROOT/f"data/processed/E042/v1/{variant}/src")
        dest.parent.mkdir(parents=True,exist_ok=True)
        blob = path.read_bytes()
        if path.name=="SelfCitationTextGenerator.java":
            instrumented = ROOT/"data/processed/E041/v1/src/de/voynich/text/SelfCitationTextGenerator.java"
            m41 = load(V41/"manifest.json")
            assert digest(instrumented)==m41["artifacts"][instrumented.relative_to(ROOT).as_posix()]
            original = (ROOT/rec["original"]).read_bytes()
            differences = [(a,b) for a,b in zip(original.splitlines(),blob.splitlines(),strict=True) if a!=b]
            (old,new), = differences
            raw = instrumented.read_bytes()
            assert raw.count(old)==1
            raw = raw.replace(old,new)
            assert [l for l in raw.splitlines() if not l.endswith(TAG.encode())]==blob.splitlines()
            blob = raw
        dest.write_bytes(blob)
        units.append(dest)
    for dest,content in ((src/"E041Runner.java",RUNNER),(src/"de/voynich/text/E041Trace.java",HELPER)):
        dest.write_text(content,encoding="utf8")
        units.append(dest)
    argfile = classes.parent/"sources.txt"
    argfile.write_text("\n".join('"'+p.as_posix()+'"' for p in units))
    run([J/"javac.exe","-J-Xmx256m","-encoding","UTF-8","-source","8","-target","8","-d",classes,"@"+str(argfile)],classes.parent)
    result = []
    for seed in (19,55):
        name = f"{variant}_{seed}"
        work = TMP/name
        (work/"generate").mkdir(parents=True,exist_ok=True)
        conf = V42/name/"conf.properties"
        assert digest(conf)==m["artifacts"][conf.relative_to(ROOT).as_posix()]
        (work/conf.name).write_bytes(conf.read_bytes())
        run([J/"java.exe","-Xmx256m","-Dfile.encoding=UTF-8","-Duser.language=en","-Duser.country=US","-Duser.timezone=UTC",
             "-Djava.io.tmpdir="+str(TMP),"-Duser.home="+str(TMP),"-De041.trace=true","-cp",classes,"E041Runner"],work)
        expected = next(r["raw_sha256"] for r in m["runs"] if r["name"]==name)
        assert digest(work/"generate/generated_text.txt")==digest(V42/name/"generate/generated_text.txt")==expected
        result.append(work/"trace.tsv")
    return result


def summarize(lines,events):
    widths = defaultdict(list)
    for row in lines:
        if not row["paragraph_final"]:
            widths[row["line"]//29].append(len(row["text"]))
    counts, strata, unique = Counter(),defaultdict(Counter),defaultdict(set)
    example = None
    for event in events:
        lid = event["line"]
        line = lines[lid-1]
        page = lid//29
        ref = median(widths[page]) if widths[page] else None
        width = len(line["text"])
        view = "unknown" if ref is None else "tight" if 10*width>=9*ref else "slack" if 5*width<=3*ref else "middle"
        remain,size = event["available"],len(event["before"])
        kind = "overflow" if remain<size else "equal" if remain==size else "room"
        assert (kind!="room")==event["trimmed"]
        assert remain==line["budget"]-event["before_line_length"]
        counts[kind]+=1
        s = strata[view]
        s[kind]+=1
        s[kind+"_"+event["position"]]+=1
        if line["budget"]<55:
            s["short_budget_"+kind]+=1
        unique[view].add(lid)
        if kind!="room":
            s["attempts"]+=1
            s[event["position"]]+=1
            if event["lookup_changed"]:
                s["changed"]+=1
                if event["accepted"] and event["lookup_survived"]:
                    s["emitted_changed_"+event["position"]]+=1
                    if len(event["lookup_in"])==len(event["lookup_out"]):
                        s["same_length_lookup_emitted_"+event["position"]]+=1
                        if size==len(event["after"]):
                            s["unchanged_word_width_"+event["position"]]+=1
                            if view=="slack" and event["position"]=="last" and example is None:
                                example=dict(candidate=event["candidate"],line=lid,reference=ref,width=width,
                                             budget=line["budget"],remaining=remain,incoming=size,trigger=kind)
                    if view=="slack" and event["position"]=="last":
                        unique["slack_changed_final"].add(lid)
        s["events"]+=1
    return dict(lines=len(lines),counts=counts,views=strata,distinct_lines={k:len(v) for k,v in unique.items()},example=example)


def main():
    m = load(V42/"manifest.json")
    for path,h in load(ROOT/"results/E026/v1/manifest.json")["toolchain"].items():
        assert digest(Path(path))==h
    runs,base,links = {},{},{}
    for variant in ("BASE","BLOCK_LR","IDENTITY"):
        for seed,path in zip((19,55),traces(variant,m),strict=True):
            if variant=="BASE":
                rec = next(r for r in load(V41/"manifest.json")["runs"] if r["name"]==f"traced{seed}")
                assert digest(path)==rec["trace_sha256"]
                assert rec["raw_sha256"]==digest(V42/f"BASE_{seed}/generate/generated_text.txt")
            mapping = {k:v for k,v in archived.MAP.items() if variant=="BASE" or
                       (variant=="BLOCK_LR" and k not in {"ol","or","al","ar"})}
            raw = path.read_text().splitlines()
            with patch.dict(archived.MAP,mapping,clear=True):
                lines,events = archived.parse("\n".join(raw))
            runs[f"{variant}_{seed}"] = dict(trace_sha256=digest(path),**summarize(lines,events))
            if variant=="BASE":
                base[seed]=raw
            else:
                i=next(i for i,(a,b) in enumerate(zip(base[seed],raw)) if a!=b)
                a,b = [x[i].split("\t") for x in (base[seed],raw)]
                assert a[:4]==b[:4] and a[0]=="T" and a[5:]==b[5:]
                links[f"{variant}_{seed}"]=dict(identical_trace_records_before=i,line=int(a[1]),candidate=int(a[2]),
                                                same_input=True,lookup_changes=(a[3]!=a[4],b[3]!=b[4]))
    OUT.write_text(json.dumps(dict(runs=runs,first_divergence=links),indent=2))
    print("Verified",list(runs),links)
if __name__=="__main__":
    main()
