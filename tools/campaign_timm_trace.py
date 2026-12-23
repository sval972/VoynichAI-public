"""Read-only instrumentation of actual accepted donor proposals in the frozen known Timm book."""
from collections import Counter,defaultdict
import json
import os
from pathlib import Path
from shutil import copyfile
from statistics import mean
import subprocess

from src.statistics.campaign_books import ROOT, observation, ordered_pages
from src.statistics.campaign_generators import check,timm_layout_class
from tools.campaign_copy_bounds import pairs
from tools.campaign_known_book import load_book,save


def replace_once(s,old,new):
    if s.count(old)!=1:
        raise ValueError("Unexpected upstream instrumentation site")
    return s.replace(old,new)


def compile_trace(out):
    m=json.loads((ROOT/"results/E026/v1/manifest.json").read_bytes())
    cmd=next(r["command"][:] for r in m["processes"] if r["name"]=="primary_19")
    classes=Path(cmd[cmd.index("-cp")+1])
    original=timm_layout_class(m,classes)/"SelfCitationTextGenerator.java"
    source=original.read_text(encoding="utf8")
    qualifier="de.voynich.text.sourcechooser.PageSourceGroupChooser."
    marker="sourceGroups = config.statistics.suggestGroupsForce(count-100);"
    source=replace_once(source,marker,marker+'\n                '+qualifier+'modeLabel="FORCED"; '+qualifier+'lineIndex=-1;')
    marker="glyphGroupList.add(morphedGroup);"
    source=replace_once(source,marker,'System.out.println("DONOR\\t"+lineArrays.size()+"\\t"+glyphGroupList.size()'
            +'+"\\t"+'+qualifier+'modeLabel+"\\t"+'+qualifier+'lineIndex+"\\t"+morphedGroup.glyphGroup);\n                                '+marker)
    chooser_name="data/processed/E026/v1/primary/src/de/voynich/text/sourcechooser/PageSourceGroupChooser.java"
    chooser=ROOT/chooser_name
    check(chooser,m["artifacts"][chooser_name])
    code=chooser.read_text(encoding="utf8")
    marker="    public I_RandomNumberGenerator randomNumberGenerator;"
    code=replace_once(code,marker,marker+"\n    public static String modeLabel; public static int lineIndex; private List<GlyphGroup> origin;")
    marker="        switch (mode) {"
    code=replace_once(code,marker,"        modeLabel=mode.name(); lineIndex=-1; origin=null;\n"+marker)
    marker="        List<GlyphGroup> sourceLine = generatedLinesList.get(line);"
    code=replace_once(code,marker,marker+"\n        lineIndex=line;")
    marker="        List<GlyphGroup> sourceLine = paragraphInitialLinesList.get(rand);"
    code=replace_once(code,marker,marker+"\n        origin=sourceLine;")
    marker="        ChooserHelper.removeInitialGallow(ret);"
    code=replace_once(code,marker,"        if (origin!=null) for (int z=0;z<generatedLinesList.size();z++) "
                      +"{if (generatedLinesList.get(z)==origin) {lineIndex=z;break;}}\n"+marker)
    for name,body in ((original.name,source),(chooser.name,code)):
        (out/name).write_bytes(body.encode())
    compiler=next(Path(k) for k in m["toolchain"] if k.endswith("/javac.exe"))
    check(compiler,m["toolchain"][compiler.as_posix()])
    check(Path(cmd[0]),m["toolchain"][Path(cmd[0]).as_posix()])
    args=[str(compiler),"-encoding","UTF-8","-g:none","-proc:none","-cp",str(classes),"-d",str(out),
          str(out/original.name),str(out/chooser.name)]
    subprocess.run(args,cwd=out,timeout=60,check=True)
    cmd[cmd.index("-cp")+1]=str(out)+os.pathsep+str(classes)
    return cmd


def main():
    base=ROOT/"results/E2359"
    source=base/"calibration_v1/reference/timm_0"
    book=load_book(source/"known_book.json.gz")
    pages=ordered_pages()
    coordinates=[(p["page"],i) for p in pages for i in range(1,p["maximum"]+1)]
    folder=ROOT/"tmp/E2359_donor_trace_v1"
    folder.mkdir(exist_ok=True)
    (folder/"generate").mkdir(exist_ok=True)
    cmd=compile_trace(folder)
    cfg=json.loads((source/"generation.json").read_bytes())
    cmd.insert(1,"-Dcampaign.roles="+cfg["provenance"][0]["roles"])
    copyfile(source/"timm/conf.properties",folder/"conf.properties")
    with (folder/"trace.txt").open("wb") as out:
        subprocess.run(cmd,cwd=folder,stdout=out,stderr=subprocess.STDOUT,timeout=120,check=True)
    current=(folder/"generate/generated_text.txt").read_bytes()
    if current!=(source/"timm/generate/generated_text.txt").read_bytes():
        raise ValueError("Instrumentation changed output")
    ledger=defaultdict(list)
    for line in (folder/"trace.txt").read_text(encoding="utf8").splitlines():
        if not line.startswith("DONOR\t"):
            continue
        _,i,j,mode,donor,text=line.split("\t")
        ix,position,di=int(i),int(j),int(donor)
        loc=coordinates[ix]
        if position!=len(ledger[loc]) or text!=book[loc][position] or di>=ix:
            raise ValueError("Output trace alignment failure")
        if mode in ("LOCALY","PARAGRAPH_INITIAL") and di<0:
            raise ValueError("Unlocalized selected line")
        donor_coord=coordinates[di] if di>=0 else None
        distance=("unlocated_stock" if donor_coord is None else "other_page" if donor_coord[0]!=loc[0] else
                  "previous_line" if donor_coord[1]==loc[1]-1 else "older_same_page")
        ledger[loc].append([mode,di,distance])
    if set(book)!=set(ledger) or any(len(ledger[k])!=len(ws) for k,ws in book.items()):
        raise ValueError("Incomplete donor evidence")
    save(base/"timm_donor_trace.json.gz",[[p,i,items] for (p,i),items in ledger.items()],True)
    result={}
    for w in ("ZL","IT"):
        rows,_=observation(book,w)
        groups=defaultdict(Counter)
        modes=Counter()
        for g,p,i,_,target in pairs(rows):
            trace=ledger[p,i+1][1:]
            if len(trace)!=len(target):
                raise ValueError("Historical tail policy differs")
            groups[g].update(t[2] for t in trace)
            modes.update(t[0] for t in trace)
        mass={name:mean(c[name]/c.total() for c in groups.values()) for name in
              ("previous_line","older_same_page","other_page","unlocated_stock")}
        result[w]=dict(targets=sum(modes.values()),modes=modes,groups=len(groups),equal_group_shares=mass)
    save(base/"timm_donor_summary.json",result)
    print(result)


if __name__=="__main__":
    main()
