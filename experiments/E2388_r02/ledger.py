"""Strictly ordered, versioned release records. Only previously committed bytes enter a stage."""
from hashlib import sha256
from pathlib import Path
import json
import os
import subprocess
from .generator import encoded

ORDER=("train","fit","prefix","predictions","oracle_lock","future","decisions","oracle_decision_lock","answers","grade")
CUSTODIAN={"train","prefix","oracle_lock","future","oracle_decision_lock","answers"}


def checksum(raw):
    return sha256(raw).hexdigest()


def once(p,data):
    if p.exists():
        if p.read_bytes()!=data:
            raise ValueError("Conflicting preserved bytes: "+p.name)
        return
    with p.open("xb") as f:
        f.write(data)
        f.flush()
        os.fsync(f.fileno())


class Ledger:
    def __init__(self, repo, directory, binding):
        self.repo=Path(repo).resolve()
        self.directory=Path(directory).resolve()
        self.rel=self.directory.relative_to(self.repo).as_posix()
        self.binding=binding

    def git(self,*args):
        return subprocess.check_output(["git",*args],cwd=self.repo,stderr=subprocess.PIPE)

    def before(self,stage):
        idx=ORDER.index(stage)
        prev=self.binding
        history={}
        commit=None
        for i,name in enumerate(ORDER[:idx]):
            rel=self.rel+"/"+name+".json"
            commits=self.git("log","--format=%H","--",rel).decode().splitlines()
            if len(commits)!=1 or commits[0]==commit:
                raise ValueError("Missing, late or edited stage "+name)
            if commit:
                self.git("merge-base","--is-ancestor",commit,commits[0])
            commit=commits[0]
            raw=self.git("show",commit+":"+rel)
            if (self.directory/(name+".json")).read_bytes()!=raw:
                raise ValueError("Working bytes differ from committed "+name)
            rec=json.loads(raw)
            if (rec["stage"],rec["index"],rec["parent"],rec["binding"])!=(name,i,prev,self.binding) or checksum(encoded(rec["data"]))!=rec["sha256"]:
                raise ValueError("Stage chain mismatch")
            history[name]=rec["data"]
            prev=checksum(raw)
        # No further work if a stage already exists, including a torn record.
        remaining=[self.rel+"/"+n+".json" for n in ORDER[idx:]]
        has_head=subprocess.run(["git","rev-parse","--verify","--quiet","HEAD"],cwd=self.repo,capture_output=True).returncode==0
        was_attempted=has_head and self.git("log","-1","--format=%H","--",*remaining).strip()
        if was_attempted or any((self.directory/(n+".json")).exists() for n in ORDER[idx:]):
            raise ValueError("Already attempted or out of order")
        return history,prev

    def publish(self,stage,previous,data):
        _,actual=self.before(stage)
        if previous!=actual:
            raise ValueError("Previous release changed")
        self.directory.mkdir(parents=True,exist_ok=True)
        once(self.directory/(stage+".json"),encoded(dict(stage=stage,index=ORDER.index(stage),binding=self.binding,
             parent=previous,sha256=checksum(encoded(data)),data=data)))
