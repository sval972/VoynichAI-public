"""Bounded raw capture for the two prespecified external TRAIN-control resources."""
import argparse
from datetime import datetime,timezone
import hashlib
import json
from pathlib import Path
from urllib import error,request

BASE=Path("results/preparation/20261123_ittb")
PREFIX="https://raw.githubusercontent.com/UniversalDependencies/UD_Latin-ITTB/r2.15/"
FILES={"readme":("README.md",128*1024),"train":("la_ittb-ud-train.conllu",64*1024**2)}


class NoRedirect(request.HTTPRedirectHandler):
    def redirect_request(self,*args):
        return None


def capture(which,attempt):
    name,cap=FILES[which]
    root=BASE/(which+str(attempt))
    if which=="train":
        gate=json.loads((BASE/"documentation_decision.json").read_bytes())
        assert gate["status"]=="QUALIFIED_FOR_EXACT_TRAIN_GET"
    if attempt==2:
        prior=json.loads((BASE/(which+"1")/"receipt.json").read_bytes())
        assert prior["status"]=="FAILED" and prior["bytes"]==0 and prior["network_retry_eligible"]
    root.mkdir(exist_ok=False)
    url=PREFIX+name
    meta=dict(url=url,started=datetime.now(timezone.utc).isoformat(),attempt=attempt,bytes=0,
              storage="binary, no semantic decode",network_retry_eligible=False)
    try:
        with request.build_opener(NoRedirect).open(request.Request(url,headers={"Accept-Encoding":"identity"}),timeout=45) as response:
            assert response.status==200 and response.geturl()==url
            meta.update(final_url=response.geturl(),headers={k:response.headers.get(k) for k in
                        ("Content-Type","Content-Length","ETag","Last-Modified","Content-Encoding")})
            with (root/"body.bin").open("xb") as stream:
                while chunk:=response.read(min(65536,cap-meta["bytes"]+1)):
                    stream.write(chunk)
                    meta["bytes"]+=len(chunk)
                    if meta["bytes"]>cap:raise ValueError("byte limit exceeded")
        payload=root/"body.bin"
        meta.update(status="CAPTURED",sha256=hashlib.sha256(payload.read_bytes()).hexdigest())
    except Exception as e:
        detail=str(e)
        meta.update(status="FAILED",detail=detail,type=type(e).__name__,
                    network_retry_eligible=not meta["bytes"] and isinstance(e,error.URLError) and
                    not isinstance(e,error.HTTPError) and any(tag in detail.lower() for tag in
                    ("10013","getaddrinfo","name resolution","permission denied","network is unreachable")))
    meta["finished"]=datetime.now(timezone.utc).isoformat()
    with (root/"receipt.json").open("x",encoding="utf8") as out:json.dump(meta,out,indent=2)
    print(json.dumps(meta))
    if meta["status"]!="CAPTURED":raise SystemExit(1)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("which",choices=FILES)
    parser.add_argument("attempt",type=int,choices=(1,2))
    args=parser.parse_args()
    capture(args.which,args.attempt)
