"""Ordinal markup inventory only. No character-data handler, reading, lemma or cross-witness key."""
from collections import Counter,defaultdict
from pathlib import Path
from xml.parsers import expat
import json,re
from tools.menota_paired_sources import raw_xml

def geometry(xml):
    # Positions are gaps after completed words. A milestone inside the next word carries that fact.
    finished=0;inside=0;body=False;hidden=0;stanzas=[];verse=None;page=None;column=None
    wordfolio={};stack=[];starts=[];changes=[];loss=[];lines=[];pagewords=defaultdict(list);tally=Counter();sample=[]
    def start(name,attrs):
        nonlocal finished,inside,body,hidden,verse,page,column
        t=name.split(":")[-1];stack.append(t)
        if t=="body":body=True
        if not body:return
        if t in ("norm","dipl"):hidden+=1
        if hidden:return
        if t=="w":
            inside+=1
            return
        if t in ("pb","cb","lb") and attrs.get("ed")=="ms":
            n=attrs.get("n");tally[t]+=1;tally[t+"_split"]+=bool(inside)
            if t=="pb":page=n;column=None
            if t=="cb":column=n
            if t in ("pb","cb"):changes.append((finished,bool(inside)))
            else:
                number=int(n) if n and re.fullmatch("-?[0-9]+",n) else None
                starts.append((finished, bool(inside),page,column,number,len(changes),len(loss)))
            if len(sample)<12 and (t!="lb" or verse is not None):
                sample.append([t,page,column,n,finished,bool(inside)])
        if t=="gap":loss.append((finished,bool(inside)))
        if t=="lg":
            tally["lg"]+=1; stanzas.append(f"{tally['lg']}/{attrs.get('n','?')}")
        if t=="l":
            assert verse is None
            verse=dict(stanza=stanzas[-1] if stanzas else None,folio=page,first=finished+1,start_column=column)
    def end(name):
        nonlocal inside,finished,body,hidden,verse
        t=name.split(":")[-1]
        if body and not hidden:
            if t=="w":
                inside-=1;finished+=1;pagewords[page].append(finished);wordfolio[finished]=page
            if t=="l":
                assert verse is not None
                verse.update(last=finished,end_folio=wordfolio.get(finished),end_column=column);lines.append(verse);verse=None
            if t=="lg":stanzas.pop()
        if body and t in ("norm","dipl"):hidden-=1
        if t=="body":body=False
        stack.pop()
    p=expat.ParserCreate();p.StartElementHandler=start;p.EndElementHandler=end;p.Parse(xml,True)
    valid={};owner={};boundaries=defaultdict(set); reasons=Counter()
    for idx,(a,b) in enumerate(zip(starts,starts[1:])):
        lo,split,pg,col,n,cut,damage=a
        hi,split2,pg2,col2,n2,cut2,damage2=b
        boundary_changes=changes[cut:cut2]
        if split or split2:why="split"
        elif not pg or n is None or n2 is None:why="unlocated"
        elif damage2!=damage:why="gap"
        elif hi<=lo:why="empty_or_reordered"
        elif boundary_changes:
            why="ok" if all(g==hi and not ins for g,ins in boundary_changes) and (pg,col)!=(pg2,col2) else "page_column_uncertain"
        else:why="ok" if (pg,col)==(pg2,col2) and n2==n+1 else "number_gap"
        reasons[why]+=1
        if why!="ok":continue
        valid[idx]=(lo+1,hi,pg,col)
        for j in range(lo+1,hi+1):
            assert j not in owner
            owner[j]=idx
        boundaries[pg].add(hi)
    # Shift only independently known end locations, on the fixed page word-gap circle.
    # Eligibility requires both original position and inverse-shift position to be observable.
    shifted={};prev={}
    for pg,ords in pagewords.items():
        cursor=dict(zip(ords,ords[1:]+ords[:1]))
        prev.update({dst:src for src,dst in cursor.items()})
        shifted[pg]={cursor[k] for k in boundaries[pg] if k in cursor}
        assert len(shifted[pg])==len(boundaries[pg])
    by=defaultdict(Counter);folio=defaultdict(Counter);examples=[]
    def add(l,k):
        by[l["stanza"]][k]+=1;folio[l["end_folio"] or "?"][k]+=1
    for l in lines:
        head,tail=l["first"],l["last"];add(l,"verse_lines")
        pid=owner.get(tail)
        if head>tail or pid is None:
            add(l,"end_unknown");continue
        pg=valid[pid][2];right=tail in boundaries[pg]
        add(l,"ends_coincident" if right else "ends_elsewhere")
        if prev.get(tail) in owner and valid[owner[prev[tail]]][2]==pg:
            add(l,"shift_eligible")
            if right:add(l,"paired_original_hits")
            if tail in shifted[pg]:add(l,"shift_hits")
        if len(examples)<4:
            examples.append(dict(stanza=l["stanza"],page=pg,verse_start=head,verse_end=tail,physical=valid[pid][:2],match=right))
    for i in range(len(lines)-3):
        q=lines[i:i+4]
        if not q[0]["stanza"] or len({l["stanza"] for l in q})!=1:continue
        l=q[-1];add(l,"quartets")
        positions=[j for x in q for j in range(x["first"],x["last"]+1)]
        if any(x["first"]>x["last"] for x in q) or any(j not in owner for j in positions):
            add(l,"quartet_unknown");continue
        ids=[owner[x["first"]] for x in q]
        exact=(ids==list(range(ids[0],ids[0]+4)) and
               len({valid[j][2:] for j in ids})==1 and
               all(valid[j][:2]==(x["first"],x["last"]) for j,x in zip(ids,q)))
        add(l,"quartet_exact" if exact else "quartet_mismatch")
    totals=sum(by.values(),Counter())
    # Preserve real empty evidence as a zero rather than a lost field.
    return dict(ms_events=tally,physical_spans=reasons,final_unbounded_line=int(bool(starts)),eligible_boundaries=sum(map(len,boundaries.values())),
                stanza_groups_with_verse=len(by),totals=totals,per_stanza=by,per_ending_folio=folio,structural_examples=examples,
                boundary_event_examples=sample)
def checks():
    xml='<TEI><body><pb ed="ms" n="1r"/><cb ed="ms" n="a"/><lb ed="ms" n="1"/><lg n="1">'
    xml+=''.join('<l><w/><w/></l><lb ed="ms" n="'+str(i+2)+'"/>' for i in range(4))+'</lg></body></TEI>'
    r=geometry(xml)["totals"]
    assert r["ends_coincident"]==4 and r["quartet_exact"]==1 and r["shift_hits"]==0
    xml=xml.replace('<w/><w/>','<w><facs><lb ed="ms" n="2"/></facs><dipl><lb ed="ms" n="2"/></dipl></w><w/>',1)
    assert geometry(xml)["ms_events"]["lb_split"]==1
def main():
    checks()
    out={b:geometry(raw_xml(b)) for b in ("AM-132-fol-Egils-saga","Wolf-Aug-9-10-4to")}
    Path("results/exploratory/20261202_egils_markup.json").write_text(json.dumps(out,indent=2)+"\n")
    for b,r in out.items():print(b,r["totals"],r["structural_examples"][:1])
if __name__=="__main__":main()
