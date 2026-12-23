"""Summaries only. The prospective manuscript middle signs are never returned or graded."""
from collections import Counter,defaultdict
import json
import sqlite3

from tools.f1r_column_frames import assigned_group, body_triplet, forecast_pairs, models
from tools.f1r_table_opportunity import EXCLUDE
from tools.gallows_word_frames import DATABASE, MANIFEST


def scoped_words(db, split, *, extractor=body_triplet):
    if split not in {"train","validation"}:
        raise ValueError("Development only")
    manifest = json.loads(MANIFEST.read_bytes())
    groups = sorted(g for g,m in manifest.items() if m["split"]==split and g not in EXCLUDE)
    forms = defaultdict(set)
    for g in groups:
        sql = """SELECT a.page,a.record_json,b.record_json FROM loci AS a JOIN loci AS b
              ON a.locus_id=b.locus_id AND a.page=b.page AND a.folio_group=b.folio_group
              AND a.split=b.split AND a.locus_type=b.locus_type
              WHERE a.folio_group=? AND a.split=? AND a.source_id='IT' AND b.source_id='ZL'
              AND a.locus_type='P0' AND a.eligible=1 AND b.eligible=1
              AND json_extract(a.record_json,'$.line_analysis_eligible')=1
              AND json_extract(b.record_json,'$.line_analysis_eligible')=1"""
        for page,one,two in db.execute(sql,(g,split)):
            if page not in manifest[g]["pages"]:
                raise ValueError("Unexpected page")
            a,b = (json.loads(r)["strict_tokens"] for r in (one,two))
            if a and b and len(a)==len(b):
                for x,y in zip(a,b):
                    if x==y and extractor(x):
                        forms[x].add(g)
    return forms


def opportunity(split):
    forecasts = forecast_pairs(models())
    groups,flanks = Counter(),Counter()
    with sqlite3.connect(DATABASE.as_uri()+"?mode=ro",uri=True) as db:
        words = scoped_words(db,split)
        for spelling,locations in words.items():
            a,_,c = body_triplet(spelling)
            if a+c in forecasts:
                flanks[a+c]+=1
                groups[assigned_group(spelling,locations)]+=1
    return dict(all_words=len(words),disagreement_words=flanks.total(),groups=len(groups),
                disagreement_frames=len(flanks),frames_with_three=sum(n>=3 for n in flanks.values()),
                largest_frame=max(flanks.values(),default=0),largest_group=max(groups.values(),default=0))


if __name__=="__main__":
    for split in ("train","validation"):
        print(split,opportunity(split))
