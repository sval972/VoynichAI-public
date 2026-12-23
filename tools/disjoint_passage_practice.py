"""Metadata intake, exposed reference verification and invented five-stage trial."""
from pathlib import Path
from random import Random
import subprocess
import sys
from tempfile import TemporaryDirectory
from tools import disjoint_passage_run as r
from tools import disjoint_passage_design as d
from tools import phase1_lock_calibration as c


def invented():
    rng=Random(55012026)
    def triple():
        return ["".join(chr(97+rng.randrange(26)) for _ in range(n)) for n in d.WIDTHS]
    parts={a:[triple() for _ in range(4)] for a in c.HELD}
    refs={l:[triple() for _ in range(15)] for l in c.MODEL}
    parts.update({c.MODEL[l]:ts for l,ts in refs.items()})
    return parts,refs


def exercise(folder,mode):
    assert folder.parent.resolve().is_relative_to(Path("tmp").resolve()) and folder.name=="disjoint-invented"
    r.stage(folder,mode,d.study_seed("0"*64,"invented-only"),invented)


def main():
    r.PREP.mkdir(parents=True,exist_ok=True)
    meta=d.census()[1]
    assert list(meta["available"].values())==[8,18,19,15,10]
    c.save(r.PREP/"capacity.json",meta)
    runtime=r.runtime()
    c.save(r.PREP/"runtime_manifest.json",runtime)
    actual=c.load(c.BOX/"reference.json")
    addresses=c.load(c.OUT/"allocation.json")["addresses"]
    records={a["author"]:a for a in c.load(c.ROOT/"receipt.json")}
    for lang,a in c.MODEL.items():
        assert r.source_parts(records[a],addresses[a])==actual[lang]
    try:d.check_overlap({"A":[["a"*n for n in d.WIDTHS]],"B":[["a"*n for n in d.WIDTHS]]})
    except ValueError:pass
    else:raise AssertionError("overlap admitted")
    with TemporaryDirectory(dir="tmp") as temporary:
        box=Path(temporary)/"disjoint-invented"
        for mode in r.MODES:
            subprocess.run([sys.executable,"-B","-m","tools.disjoint_passage_practice",str(box),mode],check=True)
        r.verify_completed(box)
        rows=r.sensitivity.write(box,box.parent/"invented_disclosure.json")
        assert len(rows)==152
        resources={mode:c.load(box/"resources"/(mode+".resources.json")) for mode in r.MODES}
        seals={mode:r.old.digest(box/(mode+".seal")) for mode in r.MODES}
        report=c.load(box/"report.json")
        assert len(report["cells"])==42 and len(report["rows"])==152
        (box/"resources/audit.resources.json").unlink()
        try:r.verify_completed(box)
        except AssertionError:pass
        else:raise AssertionError("missing final receipt passed")
    c.save(r.PREP/"practice.json",dict(roles=meta,stage_resources=resources,seals=seals,offers=76,rows=152,
           disclosed_calls=152,distinct_reference_segments=90,runtime_files=len(runtime),
           runtime_manifest_sha256=r.old.digest(r.PREP/"runtime_manifest.json"),final_receipt_defect_rejected=True))


if __name__=="__main__":
    if len(sys.argv)==1:main()
    else:exercise(Path(sys.argv[1]),sys.argv[2])
