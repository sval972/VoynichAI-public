"""Coverage only. No glyph y coordinate, mask, Yale pixel or height enters this count."""
import csv
import io
import json
import re
import sqlite3
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
from zipfile import ZipFile

from allen_page_snapshot import OUT, SOURCE, pages

PERSONAL = {"owner-traced","owner-answered"}
STAGES = ("source","ordinary_interior","upper_line","witness_address","control_position")


def summarize(groups):
    repeats = {k:v for k,v in groups.items() if len(v)>=2}
    by_leaf = Counter()
    by_word = Counter()
    for (leaf,word,pos),hits in repeats.items():
        by_leaf[leaf] += 1
        by_word[word] += 1
    return dict(sites=sum(map(len,groups.values())),repeat_sets=len(repeats),
                repeated_sites=sum(map(len,repeats.values())),leaves=len(by_leaf),forms=len(by_word),
                sets_per_leaf=dict(sorted(by_leaf.items())),largest_word_sets=max(by_word.values(),default=0),
                cross_line_sets=sum(len({(p,l) for p,l,_ in v})>1 for v in repeats.values()))


def run():
    db=sqlite3.connect(Path("data/processed/corpus.sqlite3").resolve().as_uri()+"?mode=ro",uri=True)
    receipts=json.loads((OUT/"receipts.json").read_bytes())
    allowed=pages()
    bins=defaultdict(lambda:defaultdict(set))
    losses=defaultdict(Counter)
    trust=defaultdict(Counter)
    compound=defaultdict(lambda:defaultdict(set))
    for rec in receipts["files"]:
        page=rec["page"]
        group,split=allowed[page]
        leaf=re.match(r"f\d+",page)[0]
        raw=(SOURCE/(page+".zip")).read_bytes()
        assert sha256(raw).hexdigest()==rec["sha256"]
        def table(name):
            return csv.DictReader(io.StringIO(z.read(page+"/"+name+".tsv").decode()),delimiter="\t")
        with ZipFile(io.BytesIO(raw)) as z:
            words=list(table("words"))
            letters=defaultdict(list)
            for row in table("letters"):
                letters[row["word_id"]].append((int(row["letter"]),row["eva"],row["trust"]))
                trust[row["trust"]]["letters"]+=1
        maps={}
        for w in ["IT","ZL"]:
            maps[w]={loc:json.loads(data) for loc,data in db.execute(
                "select locus_id,record_json from loci where page=? and folio_group=? and split=? and source_id=?",
                (page,group,split,w))}
        lines=defaultdict(list)
        for w in words:
            assert w["page"]==page
            lines[w["locus"]].append(w)
        for w in words:
            kind=w["trust"]
            trust[kind]["words"]+=1
            panel="personal" if kind in PERSONAL else "machine"
            word=tuple(w["reading"].split())
            rank=int(w["word"])
            loc=w["locus"]
            site=(page,loc,rank)
            rows=sorted(letters.get(w["word_id"],[]))
            if rows!=[(i,s,kind) for i,s in enumerate(word,1)]:
                losses[panel]["word_letter_index_or_trust_conflict"]+=1
                continue
            for i,s,_ in rows:
                if any(c in s.lower() for c in "ktpf"):
                    compound[panel][leaf,word,i].add(site)
            tall=[i for i,s,_ in rows if s in {"k","t","p","f"}]
            if not tall:
                losses[panel]["no_standalone_gallows_word"]+=1
                continue
            def keep(stage):
                for i in tall:
                    bins[panel,stage][leaf,word,i].add(site)
            keep("source")
            zl=maps["ZL"].get(loc)
            it=maps["IT"].get(loc)
            if zl and zl["locus_type"] in ("P0","P1") and not zl["paragraph_start"]:
                keep("noninitial_prose_including_edges")
            if not zl or zl["locus_type"] not in ("P0","P1") or zl["paragraph_start"] or zl["paragraph_end"] or not 1<rank<len(zl["segments"]):
                losses[panel]["outside_interior_word_or_prose_line"]+=1
                continue
            keep("ordinary_interior")
            prior=page+"."+str(int(zl["locus_number"])-1)
            upper=maps["ZL"].get(prior)
            neighbors=[r for r in lines[prior] if r["image"]==w["image"] and r["image"]
                       and r["box_x0"] and r["box_x1"]]
            if not upper or upper["locus_type"] not in ("P0","P1") or upper["paragraph_end"] or len(neighbors)<2:
                losses[panel]["no_previous_prose_line_with_two_boxes"]+=1
                continue
            keep("upper_line")
            left,right=int(w["box_x0"] or 0),int(w["box_x1"] or 0)
            low=min(int(r["box_x0"]) for r in neighbors)
            high=max(int(r["box_x1"]) for r in neighbors)
            width=right-left
            room = width>0 and low<=left<right<=high and (left-2*width>=low or right+2*width<=high)
            if room:
                keep("upper_with_shift_before_IT")
            if (it and len(it["segments"])>=rank
                    and it["segments"][rank-1]==zl["segments"][rank-1]=="".join(word)):
                keep("same_ordinal_regardless_of_line_length")
            if (it and len(it["segments"])==len(zl["segments"])
                    and it["segments"][rank-1]==zl["segments"][rank-1]=="".join(word)):
                keep("same_ordinal_local_agreement")
                if room:
                    keep("local_agreement_with_shift")
            if not (it and it["locus_type"]==zl["locus_type"] and it["line_analysis_eligible"]
                    and zl["line_analysis_eligible"] and not it["paragraph_start"] and not it["paragraph_end"]
                    and len(it["segments"])==len(zl["segments"])
                    and it["segments"][rank-1]==zl["segments"][rank-1]=="".join(word)
                    and maps["IT"].get(prior,{}).get("locus_type")==upper["locus_type"]):
                losses[panel]["witness_or_address_uncertain"]+=1
                continue
            keep("witness_address")
            # A metadata upper bound on control availability. Both halves of the
            # comparison must later be masked, spaced and assessed on the pixels.
            if not room:
                losses[panel]["no_lateral_room_for_disjoint_equal_footprint"]+=1
                continue
            keep("control_position")
    return dict(trust=trust,word_exclusions=losses,
                counts={p:{s:summarize(bins[p,s]) for s in (*STAGES,"noninitial_prose_including_edges",
                    "upper_with_shift_before_IT","same_ordinal_regardless_of_line_length",
                    "same_ordinal_local_agreement","local_agreement_with_shift")}
                    for p in ("personal","machine")},
                generous_including_compounds={p:summarize(compound[p]) for p in ("personal","machine")})


if __name__=="__main__":
    result=run()
    (OUT/"coverage.json").write_text(json.dumps(result,indent=2)+"\n",encoding="utf8")
    print(result["trust"])
    for panel,counts in result["counts"].items():
        print(panel,[(stage,d["sites"],d["repeat_sets"],d["leaves"]) for stage,d in counts.items()])
