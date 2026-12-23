"""Preflight only. No attempt, mixed packet read, SQLite connection or imports of launches."""
from pathlib import Path
import json
import os
import subprocess
import sys
from hashlib import sha256

HERE=Path(__file__).absolute().parent
ROOT=HERE.parents[1]
sys.path.extend(map(str,(HERE,ROOT/"tools/causal_launch")))
import runtime
from pair_roster import META, scope, counts, oid, need

EXTRA={"results/preparation/parisel_masked_scale.json":"ed747a1fd9afd5274ed3ee867167603e6ad8f4fb",
       "results/preparation/parisel_masked_scale_pilot.json":"906cfbff5c1184b0ed0b0ec0645d4d00d34d91de"}
REV="4c6187d272ef6a3d73f8bb9edd41d277703cd225"


def check():
    need(Path.cwd()==ROOT==runtime.ROOT and sys.flags.isolated and sys.flags.no_site
         and sys.dont_write_bytecode and len(sys.argv)==1)
    raw=(ROOT/"tools/locality_launch/pins.json").read_bytes()
    need(sha256(raw).hexdigest()=="b3557485f6dae743a2b9504b707af9f8a700ddae83fda98f8960bddb8cc76236")
    doc=json.loads(raw)
    need(all(runtime.digest(ROOT/p)==h for p,h in doc["scripts"].items()))
    runtime.repo_guard(ROOT,doc["config"])
    need(runtime.inventory()==doc["runtime"])
    db=runtime.plain(ROOT/"data/processed/corpus.sqlite3")
    s=db.stat()
    need(s.st_nlink==1 and [s.st_size,s.st_mtime_ns,s.st_birthtime_ns,s.st_dev,s.st_ino]==doc["identity"])
    need(not any(os.path.lexists(str(db)+x) for x in ("-wal","-shm","-journal")))
    need(not any(os.path.lexists(ROOT/"tmp"/x) for x in ("local-pairs-empty-cache","local-pairs-sole-attempt")))
    def call(*args):
        p=subprocess.run([runtime.GIT,"--no-replace-objects","--no-lazy-fetch",*args],
                         env=runtime.env(),capture_output=True,timeout=12,stdin=subprocess.DEVNULL)
        need(p.returncode==0 and not p.stderr)
        return p.stdout
    pins=doc["blobs"] | EXTRA
    tree=call("ls-tree","-z",REV,"--",*pins)
    need(tree.endswith(b"\0") and sorted(tree[:-1].split(b"\0"))==sorted(
        f"100644 blob {h}\t{k}".encode() for k,h in pins.items()))
    payload=[]
    for path,h in META.items():
        need(h==pins[path])
        data=call("cat-file","blob",h)
        need(oid(data)==h)
        payload.append(data)
    pages,strata=scope(*payload)
    need(strata and set(strata)<=pages.keys())
    print("Checked metadata schema, tree, runtime and attributes",counts(pages))


if __name__=="__main__":
    try:
        check()
    except BaseException:
        raise SystemExit(1) from None
