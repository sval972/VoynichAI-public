"""Seal anonymous Copiale body-line subspans on the twelve discovery pages.

The opaque JSON has no metadata or private key. The grade relation is never
opened during source preparation. Exact source code spellings are preserved.
"""
from collections import Counter
from hashlib import sha256
import gzip
import json
from pathlib import Path
import secrets
import string

META=Path("results/E674/v1/SOURCE/source_alignment.jsonl.gz")
META_HASH="0e2d2e7c21b20377e8e64c11182295af5b360228af71c1054edcd8abf7db231c"
RELEASED=Path("results/E2347/producer_source.json")
AUDIT=Path("results/E2347/auditor_source.json")
RELEASED_HASH="b409105f2a5b1be17e17585f0d538875cc52502e016288cbda5439ac35ee3080"
CIPHER=Path("data/raw/authentic_ciphers/LR080_delivery_v2/cipher_transcription/hop_0.body")
PRIVATE=Path("downloads/copiale_space_private_20261203")
PUBLIC=Path("results/preparation/20261203_copiale_space")


def canonical(value):
    return (json.dumps(value,ensure_ascii=True,separators=(",",":"),sort_keys=True)+"\n").encode("ascii")


def verified(path,expected):
    data=path.read_bytes()
    if sha256(data).hexdigest()!=expected:
        raise ValueError(f"Wrong source commitment: {path.name}")
    return data


def physical_rows():
    info=json.loads(gzip.decompress(verified(META,META_HASH)))["candidate_pairs"]
    source_a=verified(RELEASED,RELEASED_HASH)
    assert verified(AUDIT,RELEASED_HASH)==source_a
    proofs=json.loads(source_a)["intervals"]
    spans={(a,b):h for a,b,h in proofs}
    by_page=Counter()
    result=[]
    with CIPHER.open("rb",buffering=0) as stream:
        for event in info:
            page=int(event["page_id"])
            if not 1<=page<=12 or event["pair_role"]!="BODY_FORMAT_CORRESPONDENCE_CANDIDATE":continue
            a,b=event["cipher_raw_byte_interval"]
            key=spans[a,b]
            stream.seek(a)
            raw=stream.read(b-a)
            assert sha256(raw).hexdigest()==key and len(raw.splitlines())==1 and not raw.lstrip().startswith(b"#")
            codes=raw.decode("utf-8").split()
            assert len(codes)>0 and event["cipher_field_indices"]==list(range(len(codes)))
            by_page[page]+=1
            result.append(dict(page=page,line=by_page[page],source_line=event["cipher_v1_line_index"],
                               event=event["event_index"],interval=[a,b],sha256=key,codes=codes))
    assert len(by_page)==12 and len(result)==203
    assert [r["interval"] for r in result]==[[a,b] for a,b,_ in proofs[:len(result)]]
    return result,info


def reason(code,in_brace):
    if in_brace or code in ("{","}"):
        return "bracketed_notation"
    if ".."==code or code=="..." or "?" in code or "%" in code or "*" in code:
        return "editorial_or_uncertain"
    if code==":":return "dual_role_colon"
    if code==".":return "full_stop"
    if code=='"':return "quotation_mark"
    if all(c in string.punctuation for c in code):return "other_literal_punctuation"
    return None


def partition(codes):
    spans=[];dropped=[];current=[];inside=False
    for i,c in enumerate(codes):
        if c=="{":
            assert not inside
            inside=True
        why=reason(c,inside)
        if why:
            if current:spans.append(current);current=[]
            dropped.append([i,c,why])
        else:current.append(i)
        if c=="}":
            assert inside
            inside=False
    assert not inside,"Open bracket requires audit before release"
    if current:spans.append(current)
    assert sorted(i for span in spans for i in span)==[i for i in range(len(codes)) if i not in {x[0] for x in dropped}]
    assert all(span==list(range(span[0],span[-1]+1)) for span in spans)
    return spans,dropped


def build():
    rows,meta=physical_rows()
    fragments=[]
    for r in rows:
        spans,r["dropped"]=partition(r["codes"])
        for span in spans:fragments.append([r["event"],span])
    by_event={r["event"]:r for r in rows}
    inventory={by_event[e]["codes"][i] for e,span in fragments for i in span}
    PRIVATE.mkdir(parents=True,exist_ok=True);PUBLIC.mkdir(parents=True,exist_ok=True)
    keyfile=PRIVATE/"source_seal.json"
    if not keyfile.exists():
        names=secrets.SystemRandom().sample(range(2**30),len(inventory))
        mapping=dict(zip(sorted(inventory),names,strict=True))
        secrets.SystemRandom().shuffle(fragments)
        record=dict(source_meta=META_HASH,proof=RELEASED_HASH,mapping=mapping,rows=rows,
                    shuffled_subspans=fragments,nonce=secrets.token_hex(32))
        with keyfile.open("xb") as f:f.write(canonical(record))
    key=json.loads(keyfile.read_bytes())
    assert key["rows"]==rows and set(key["mapping"])==inventory and len(set(key["mapping"].values()))==len(inventory)
    assert sorted(key["shuffled_subspans"])==sorted(fragments)
    encoded={"lines":[[key["mapping"][by_event[e]["codes"][i]] for i in span] for e,span in key["shuffled_subspans"]]}
    raw=canonical(encoded);dst=PUBLIC/"anonymous.json"
    if dst.exists():assert dst.read_bytes()==raw
    else:
        with dst.open("xb") as f:f.write(raw)
    counts=Counter(s[2] for r in rows for s in r["dropped"])
    left=[e for e in meta if 13<=int(e["page_id"])<=60 and e["pair_role"]=="BODY_FORMAT_CORRESPONDENCE_CANDIDATE"]
    summary=dict(discovery_pages=12,physical_body_lines=len(rows),raw_slots=sum(len(r["codes"]) for r in rows),
                 contiguous_units=len(encoded["lines"]),opaque_types=len(inventory),used_slots=sum(map(len,encoded["lines"])),
                 excluded_slots=dict(sorted(counts.items())),catchwords_excluded=sum(1 for e in meta if
                    1<=int(e["page_id"])<=12 and e["pair_role"]=="CATCHWORD_FORMAT_CORRESPONDENCE_CANDIDATE"),
                 untouched_metadata_only={"pages":len({e["page_id"] for e in left}),"body_lines":len(left),
                    "original_fields_before_eligibility":sum(len(e["cipher_field_indices"]) for e in left)},
                 anonymous_sha256=sha256(raw).hexdigest(),private_seal_sha256=sha256(keyfile.read_bytes()).hexdigest())
    assert summary["raw_slots"]==summary["used_slots"]+sum(counts.values())
    out=PUBLIC/"roster.json"
    if out.exists():assert out.read_bytes()==canonical(summary)
    else:
        with out.open("xb") as f:f.write(canonical(summary))
    print(json.dumps(summary,sort_keys=True))


if __name__=="__main__":
    build()
