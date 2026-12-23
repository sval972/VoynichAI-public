"""Check each bound's source and construct the restricted/expanded upper witness."""
from tools.stock_r02_proof import strict,expansion
from tools.check_three_stock import alternate


def below(a,b):
    if a==b:return True
    if "_" not in a or "_" not in b:return False
    av,au=a.split("_");bv,bu=b.split("_")
    return (av==bv or av=="agreed") and (au==bu or au=="raw")


def check(certs,counts,bounds):
    for name,c in certs.items():strict(c,name,counts[name])
    alternatives={}
    for name,by_drop in bounds.items():
        for e,row in by_drop.items():
            low,high=row["closed"]
            src,error=row["lower_source"]
            dest=row["upper_source"]
            assert below(src,name) and below(name,dest)
            def align(w,a,b):
                return expansion(w) if a.endswith("_compound") and b.endswith("_raw") else w
            source_types={align(w,name,src) for w in counts[name]}
            assert set(counts[src])<=source_types
            # Restrict any putative survivor cover of the destination to the
            # source types; at most e source words disappear. Expansion permits
            # its compound cuts in raw. This would contradict the replayed lower.
            assert error>=int(e) and certs[src]["lower"][str(error)]==low
            assert low==max(v for s,c in certs.items() if below(s,name)
                for d,v in c["lower"].items() if int(d)>=int(e))
            assert high==min(c["upper"] for s,c in certs.items() if below(name,s)) and low<=high
            if int(e):continue
            proof=certs[dest]
            mapped={align(w,dest,name):[align(piece,dest,name) for piece in cut]
                    for w,cut in zip(proof["words"],proof["cuts"])}
            assert len(mapped)==len(proof["words"]) and set(counts[name])<=mapped.keys()
            ws=sorted(counts[name])
            cuts=[mapped[w] for w in ws]
            assert all("".join(cut)==w for w,cut in zip(ws,cuts))
            actual=max(len({cut[r] for cut in cuts}) for r in range(3))
            assert actual<=high
            if high<=44:
                alternatives[name]=dict(achieved=actual,source=dest,
                    single_change=alternate(dict(words=ws,counts=[counts[name][w] for w in ws],
                                                 cuts=cuts,upper=actual)))
    return alternatives
