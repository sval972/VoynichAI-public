"""Granted-number historical lexical control on two pinned Latin editions."""
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from html import unescape
from pathlib import Path
import json
import re
import unicodedata
import xml.etree.ElementTree as ET

ROOT = Path("literature/raw")
GROUPS = ("ajv", "bkr", "clw", "dms", "enx", "fot", "gpy", "hqu", "iz")
DIGIT = {c: str(i) for i, chars in enumerate(GROUPS, 1) for c in chars}
assert len(DIGIT) == 26


def normalized(s):
    return "".join(c for c in unicodedata.normalize("NFD", s.lower()) if not unicodedata.combining(c))


@lru_cache(None)
def outputs(s, liberal):
    @lru_cache(None)
    def suffix(i):
        if i == len(s):
            return {""}
        if s[i] == " ":
            return suffix(i+1)
        options = [(DIGIT[s[i]],1)]
        if liberal=="union" and s[i]=="u":
            options.append(("1",1))
        if liberal and s[i]=="x":
            options.append(("4",1))
        if liberal and s.startswith("us",i):
            options.append(("9",2))
        return {digit+tail for digit,step in options for tail in suffix(i+step)}
    return suffix(0)


def corpus():
    path = ROOT/"MACER_DEGREES_20261203/baudet1845.htm"
    assert sha256(path.read_bytes()).hexdigest()=="652a746bbd12eb2871e652be9e48b63d27c0512b99318305cfd25411295e37f9"
    rows=re.findall(r"<tr\b[^>]*>(.*?)</tr>",path.read_text(encoding="utf8"),re.S|re.I)
    assert len(rows)==155
    data=[]
    for n in range(1,78):
        c=re.findall(r"<td\b[^>]*>(.*?)</td>",rows[2*n-1],re.S|re.I)[0]
        field=" ".join(unescape(re.sub("<[^>]+>"," ",c)).split())
        name=re.fullmatch(r"[IVXLCDM]+\. (.+?)\.?",field)[1]
        data.append((f"M.{n:02}",name))
    path=ROOT/"F1R_MSI/pliny_perseus_lat2.xml"
    assert sha256(path.read_bytes()).hexdigest()=="113b3df1fa7efe9fbb337fac01aec07cee474ca533386c1b6f3332fd34251c37"
    root=ET.fromstring(path.read_bytes())
    for e in root.iter():
        e.tag=e.tag.rsplit("}",1)[-1]
    def maintext(e):
        return (e.text or "")+"".join(("" if child.tag in ("note","pb","milestone") else maintext(child))+(child.tail or "") for child in e)
    skip={
      20:{7,37,45,50,51,76,84,85,88,90,91,101,102},
      27:{7,16,19,22,26,34,39,42,55,59,82,109},
    }
    excluded=[]
    for book,lo,hi in [(20,2,113),(27,1,117)]:
        ch=root.find(f".//div[@subtype='book'][@n='1']/div[@n='{book}']")
        fields=[" ".join(maintext(p).split()) for p in ch.findall("p")]
        for j in range(lo,hi+1):
            rid=f"P.{book}.{j:03}"
            s=fields[j-1]
            if j in skip[book]:
                excluded.append((rid,"mixed, faulty or non-plant field",s)); continue
            if book==20 and j==16:continue
            if book==20 and j==15:s+=" "+fields[15]
            if book==27 and j==1:
                s=s[s.index("aconitum"):].split(", med.")[0]
            if book==27 and j==27:s=s.split(";")[0]
            s=re.sub(r"\s*\([\d. ]+\)$","",s)
            s=re.sub(r"\s+[IVXLCDM]+\.?$","",s).strip()
            pieces=re.split(r"\s+(?:sive|quae|quod|quam nostri|quam Graeci)\s+",s)
            for name in pieces:
                if re.fullmatch(r"[a-z]+(?: [a-z]+){0,2}",normalized(name)) and not re.search(r"\b(?:de|ad|et|ex|medicinae|genus)\b",name,re.I):
                    data.append((rid,name))
                else:excluded.append((rid,"unresolved alternative",name))
    return sorted(set(data)),excluded


def exposed(name):
    s=normalized(name)
    return s.startswith(("papav","piper","pepp"))


def score(inventory,queries,liberal):
    numbers=defaultdict(set)
    ends=defaultdict(set)
    for row in inventory:
        for num in outputs(normalized(row[1]),liberal):
            numbers[num].add(row);ends[len(num),num[-1]].add(row)
    counts=Counter()
    collisions=[]
    for rid,name in queries:
        s=normalized(name); q=(rid,name)
        num=next(iter(outputs(s,False)))
        def analyze(tag,rows):
            names={normalized(x[1]) for x in rows}
            ids={x[0] for x in rows}
            counts[tag+'_queries']+=1
            counts[tag+'_unique_correct_name']+=names=={s}
            counts[tag+'_unique_correct_entry']+=ids=={rid}
            counts[tag+'_ambiguous_name']+=len(names)>1
            counts[tag+'_ambiguous_entry']+=len(ids)>1
            counts[tag+'_none']+=not rows
            return names,ids
        for tag,matched in [('full',numbers[num]),('ending',ends[len(num),num[-1]])]:
            analyze(tag,matched)
            for kind,wrong in [('entry',{x[0] for x in matched if x[0]!=rid}),
                               ('name',{normalized(x[1]) for x in matched if normalized(x[1])!=s})]:
                counts[tag+'_absent_'+kind+'_'+('refuse' if not wrong else 'one_wrong' if len(wrong)==1 else 'ambiguous')]+=1
        alternatives=[r for r in inventory if r[0]!=rid and normalized(r[1])!=s
                      and (len(num),num[-1]) in {(len(n),n[-1]) for n in outputs(normalized(r[1]),False)}]
        if alternatives:
            rival=min(alternatives,key=lambda r:(abs(len(r[1])-len(name)),*r))
            counts['matched_rival_tie' if rival in numbers[num] else 'matched_rival_excluded']+=1
        else:counts['no_matched_rival']+=1
        variants=outputs(s,liberal)
        opinions=[len({x[0] for x in numbers[k]})==1 for k in variants]
        counts['all_outputs_unique_entry']+=all(opinions)
        counts['some_outputs_unique_entry']+=any(opinions)
        counts['given_grant_variants']+=len(variants)
        for r in sorted(numbers[num]):
            if r[0]!=rid:
                collisions.append([rid,name,num,*r])
    return dict(counts=dict(sorted(counts.items())), collisions=collisions)


def main():
    assert outputs("xus",True)=={"484","584","49","59"}
    assert outputs("u s",True)=={"84"}
    # Each omitted entry can be falsely recovered as a different entry even with an exact numeral grant.
    toy=score([("a","ab"),("b","jk")],[("a","ab")],False)["counts"]
    assert toy["full_absent_entry_one_wrong"]==toy["matched_rival_tie"]==1
    data,excluded=corpus()
    assert not any(name=="IIII" for _,name in data)
    assert ("P.27.001","aconitum") in data and ("P.27.001","scorpion") in data
    panels={}
    for source in ("M","P","both"):
        own=[r for r in data if source=="both" or r[0].startswith(source)]
        queries=[r for r in own if not exposed(r[1])]
        for tag,lex in [('own',own),('expanded',data)]:
            if source=="both" and tag=="expanded":continue
            panels[source+'/'+tag]={}
            for mode in (False,True,"union"):
                panels[source+'/'+tag]['page546_union' if mode=='union' else 'liberal' if mode else 'strict']=score(lex,queries,mode)
    index=defaultdict(list)
    for row in data:
        for digits in sorted(outputs(normalized(row[1]),True)):
            index[digits].append(row)
    result=dict(liberal_index=dict(sorted(index.items())),inventory=data,excluded=excluded,exposed=[r for r in data if exposed(r[1])],panels=panels)
    Path("results/preparation/brumbaugh_numeral_control.json").write_text(json.dumps(result,ensure_ascii=False,indent=2)+"\n",encoding="utf8")
    for tag,panel in panels.items():
        c=panel['strict']['counts']
        print(tag, {n:c.get(n,0) for n in ("full_queries","full_unique_correct_name","full_unique_correct_entry","ending_unique_correct_entry","matched_rival_excluded","matched_rival_tie","no_matched_rival")})

if __name__ == "__main__":
    main()
