"""Can unordered paired line counts ever realize one mark-phase map in FSG and Currier?"""
from collections import Counter
import json
import re
from tools.f49_tally import connect, margins


def alphabet_count(raw):
    text=json.loads(raw)["text_without_comments"]
    if not re.fullmatch(r"[A-Za-z0-9.,]+",text):
        raise ValueError("Nonliteral unit in scoped row")
    return sum(c.isalnum() for c in text)


def check():
    with connect() as db:
        tags=margins(db)
        db.create_function("count_codes",1,alphabet_count)
        # Group the paired differences inside SQLite before any record is returned.
        result=db.execute("""WITH counts AS (
            SELECT json_extract(record_json,'$.locus_number') AS k, COUNT(DISTINCT source_id) AS witnesses,
              COUNT(*) AS records, MAX(CASE WHEN source_id='CD' THEN count_codes(record_json) END) AS cd,
              MAX(CASE WHEN source_id='FG' THEN count_codes(record_json) END) AS fg
            FROM loci WHERE page='f49v' AND folio_group='f49' AND split='validation'
              AND locus_type='P0' AND source_id IN ('CD','FG')
              AND json_extract(record_json,'$.locus_number') BETWEEN 2 AND 40 GROUP BY k)
            SELECT cd-fg, count(*),MIN(witnesses),MAX(records) FROM counts GROUP BY cd-fg""").fetchall()
        if any(w!=2 or n!=2 for delta,count,w,n in result) or sum(v for d,v,w,n in result)!=20:
            raise ValueError("Wrong paired stock")
    delta=Counter({d:v for d,v,w,n in result})
    transitions=sum(a is not None and b is not None for a,b in zip(tags,tags[1:]))
    minimum_period=len(set(tags)-{None})
    if max(abs(d) for d in delta)>=minimum_period:
        raise ValueError("Nonzero modular agreement may be possible")
    return dict(minimum_period=minimum_period,adjacent_observed_steps=transitions,
                code_count_difference_histogram=dict(sorted(delta.items())),equal_pairs=delta[0],
                paired_permutation_can_support=(None if delta[0]>=transitions else False))


if __name__=="__main__":
    print(json.dumps(check(),indent=2))
