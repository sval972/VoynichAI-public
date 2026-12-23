"""Grade committed E2388 declarations, keeping address, forecast and source membership distinct."""
from collections import Counter, defaultdict

from tools.book_iv_challenge_custody import encoded
from tools.book_iv_challenge_inference import load
from tools.book_iv_challenge_stages import OUT, release, write_once


def grade(reader, decisions, truth):
    groups=defaultdict(Counter)
    detail=[]
    for block,offers in truth.items():
        for oid,t in offers.items():
            r=reader[block][oid]
            d=decisions[block][oid]
            positive=t["kind"]=="present"
            clean=not (t["in_reference"] or t["in_fit"])
            address=bool(positive and r["address"]==t["address"])
            forecast=r["letters"]
            whole=bool("".join(x or "?" for x in forecast)==t["truth"])
            admitted=d["accepted"]
            correct=admitted and address and whole
            verified=[(c==y and ok) for c,y,ok in zip(forecast,t["truth"],d["independently_readable"],strict=True)]
            word_hits=sum(address and span in r["word_spans"] and all(verified[slice(*span)]) for span in t["spans"])
            s=dict(offers=1,empty_or_unmapped_prefix=r["candidates"] is None,
                   no_location=r["candidates"]==0,single_offset=r["candidates"]==1,
                   multiple_offsets=r["candidates"] is not None and r["candidates"]>1,
                   unique_work=r["work"] is not None,unique_address=r["address"] is not None,
                   correct_address=address,correct_exact_location=bool(positive and r["location"]==[t["witness"],t["address"],t["offset"]]),
                   all_slots=len(forecast),forecasted=sum(c is not None for c in forecast),
                   wrong_forecasts=sum(c is not None and c!=y for c,y in zip(forecast,t["truth"])),
                   independently_verified_letters=sum(verified),available_words=len(t["spans"]),
                   verified_words=word_hits,correct_accepted=correct,clean_correct_accepted=correct and clean,
                   false_accepted=admitted and not correct,abstained=not admitted)
            for key in (t["kind"]+"/all",t["kind"]+("/clean" if clean else "/overlap")):
                groups[t["book"]+"/"+key].update(s)
            detail.append(dict(id=oid,block=block,**t,**s,letters_verified=[c for c,ok in zip(forecast,verified) if ok]))
    return dict(groups=dict(groups),offers=detail)


def main():
    release()
    answer=load("truth")
    declarations=load("declarations")
    results={method:grade(load(method),rows,answer) for method,rows in declarations.items()}
    def numbers(method,book):
        g=results[method]["groups"]
        return g[book+"/present/all"]["clean_correct_accepted"], sum(c["false_accepted"] for k,c in g.items() if k.startswith(book+"/") and k.endswith("/all"))
    decisions={}
    for book in ("GEN","EXO"):
        f,err=numbers("fitted_prefix",book)
        baseline,_=numbers("free_prefix",book)
        oracle,oe=numbers("oracle_prefix",book)
        decisions[book]=dict(fitted_clean=f,free_clean=baseline,oracle_clean=oracle,
                             fitted_false=err,oracle_false=oe,pass_fitted=f>=2 and f>baseline and err==0,
                             pass_oracle=oracle>=2 and oracle>baseline and oe==0)
    write_once(OUT/"grade.json",encoded(dict(results=results,decisions=decisions)))


if __name__=="__main__":
    main()
