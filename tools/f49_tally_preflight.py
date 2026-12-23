"""Run the revision's source-integrity checks without returning ordered body lengths."""
from hashlib import sha256
import json
import re

from tools.f49_tally import ROOT, TAG, WITNESSES, margins

SOURCE = {"IT":"7f27a8b0feed8f6de0a99900df6bf912dd1d295c38e5f830bac8b41c3f536fb5",
          "ZL":"bf5b6d4ac1e3a51b1847a9c388318d609020441ccd56984c901c32b09beccafc"}
PARSER = "9400fa662fc5b4c7ac64393cade84f4bc5dbf0b02203ef61aa4e847543ec87d1"
FROZEN_MARGINS = "68d9c2603d6192872b4a790dd3618adc78390c8aebc92173cfe0b96219c543a2"


def margin_series(db, witness):
    query = """SELECT record_json FROM loci WHERE source_id=? AND split=? AND page='f49v'
                AND folio_group='f49' AND locus_type='L0' AND json_extract(record_json,'$.locus_number')<=41
                ORDER BY json_extract(record_json,'$.locus_number')"""
    records = [json.loads(row) for row, in db.execute(query,(witness,TAG))]
    if [r["locus_number"] for r in records] != list(range(1,42,2)):
        raise ValueError("Missing margin row")
    series = []
    for r in records:
        n = r["locus_number"]
        loc = "@" if n==1 else "*"
        raw = r["raw_source_lines"]
        if not isinstance(raw,str) or len(raw.splitlines())!=1:
            raise ValueError("Missing or multiline margin")
        matched = re.fullmatch(fr"<f49v\.{n},{re.escape(loc)}L0>[ \t]*(\S+)[ \t]*",raw)
        if not matched or matched[1]!=r["text_without_comments"]:
            raise ValueError("Raw margin and parsed margin differ")
        series.append(matched[1])
    return series


def preflight(db):
    if sha256((ROOT/"src/corpus/ivtff.py").read_bytes()).hexdigest()!=PARSER:
        raise ValueError("Parser changed")
    series = {w:margin_series(db,w) for w in WITNESSES}
    agreed = [a if a==b and re.fullmatch("[a-z]",a) else None for a,b in zip(*series.values())]
    fingerprint = sha256(json.dumps(agreed,separators=(",",":")).encode()).hexdigest()
    if fingerprint!=FROZEN_MARGINS or margins(db)!=agreed:
        raise ValueError("Frozen margins disagree")
    results = {}
    where = """ FROM loci WHERE source_id=? AND split=? AND page='f49v' AND folio_group='f49'
                AND json_extract(record_json,'$.locus_number')<=41"""
    for w in WITNESSES:
        def valid(record):
            r = json.loads(record)
            n = r["locus_number"]
            role,locator = ("P0","=") if n%2==0 else ("L0","@" if n==1 else "*")
            return (r["source_sha256"]==SOURCE[w] and r["format_version"]=="2.0"
                    and r["alphabet"]=={"IT":"EvaT","ZL":"Eva-"}[w] and r["locus_type"]==role and r["locator"]==locator
                    and "linked_fragment" in r["line_analysis_exclusions"]
                    and r["raw_source_lines"].startswith(f"<f49v.{n},{locator}{role}>"))
        db.create_function("verify_linkage",1,valid)
        n,distinct,passed = db.execute("SELECT count(*),count(DISTINCT json_extract(record_json,'$.locus_number')),sum(verify_linkage(record_json))"+where,(w,TAG)).fetchone()
        if (n,distinct,passed)!=(41,41,41):
            raise ValueError("Unexpected source, role, linkage or multiplicity")
        results[w] = dict(raw_margins=21,verified_loci=n,source=SOURCE[w])
    return dict(witnesses=results,parser=PARSER,retained=15,omitted=6)
