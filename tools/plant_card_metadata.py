"""Retrieve only the public ZIP directory or named metadata members; exclude all card ratings."""
import argparse
from hashlib import sha256
import json
from pathlib import Path
import struct
from urllib.request import Request, urlopen
from src.corpus.zip_ranges import directory, local_header, member
from src.statistics.campaign_generators import ROOT

BASE = ROOT/"literature/raw/MARGIN_COLUMN"
RECORD = BASE/"plant_cards_record.json"


def interval(url, a, b, size):
    query = f"?range={a}-{b}"
    request = Request(url+query, headers={"Range": f"bytes={a}-{b}", "Accept-Encoding":"identity"})
    with urlopen(request,timeout=35) as response:
        if response.status!=206 or response.headers.get("Content-Range")!=f"bytes {a}-{b}/{size}":
            raise ValueError("Exact byte range unavailable")
        data = response.read(b-a+2)
        if len(data)!=b-a+1:
            raise ValueError("Unexpected response length")
        return data


def catalog(archive):
    url = archive["links"]["self"]
    size = archive["size"]
    end = interval(url,size-22,size-1,size)
    fields = struct.unpack("<4s4H2IH",end)
    if fields[0]!=b"PK\x05\x06" or fields[-1] or fields[6]+fields[5]!=size-22:
        raise ValueError("Unexpected ZIP directory")
    start = fields[6]
    central = interval(url,start,size-23,size)+end
    info = directory(central,start,size)
    return url,size,start,info,central


def retrieve(selected=None, collection="plant_cards"):
    record = json.loads((BASE/(collection+"_record.json")).read_bytes())
    archive, = [item for item in record["files"] if item["key"].endswith(".zip")]
    url,size,start,info,central = catalog(archive)
    (BASE/(collection+"_directory.bin")).write_bytes(central)
    if not selected:
        print(json.dumps([e["path"] for e in info["entries"]],indent=2))
        return
    if selected not in ALLOWED[collection]:
        raise ValueError("Only named metadata permitted")
    entry, = [e for e in info["entries"] if e["path"]==selected]
    offset = entry["offset"]
    header = interval(url,offset,offset+29,size)
    n,extra = local_header(header,entry)
    stop = offset+30+n+extra+entry["compressed_bytes"]
    if stop>start:
        raise ValueError("Member overlaps directory")
    data = member(header,interval(url,offset+30,stop-1,size),entry)
    dest = BASE/(collection+"_"+Path(selected).name)
    dest.write_bytes(data)
    print(selected,len(data),sha256(data).hexdigest())


ALLOWED = {"plant_cards":{"README.md", "cards_key.csv", "sources.csv", "coding_menu_ru.tsv"},
           "workshop":{"voynich_replication/README.md",
                       "voynich_replication/analysis/test_noise.py",
                       "voynich_replication/analysis/voy_parse.py",
                       "voynich_replication/analysis/test_accept_soft.py",
                       "voynich_replication/analysis/test_sandhi.py",
                       "voynich_replication/analysis/test_hybrid.py",
                       "voynich_replication/analysis/test_respace.py",
                       "voynich_replication/analysis/test_parisel4.py",
                       "voynich_replication/analysis/test_secburst.py",
                       "voynich_replication/data/research/pliny_norm.txt",
                       "voynich_replication/data/research/corpora/naibbe_tables_greshko2025.csv",
                       "voynich_replication/analysis/test_verbose_cipher.py",
                       "voynich_replication/analysis/external/vgcmi/imagetext.py"}}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("selected",nargs="?")
    parser.add_argument("--collection",choices=tuple(ALLOWED),default="plant_cards")
    args = parser.parse_args()
    retrieve(args.selected,args.collection)
