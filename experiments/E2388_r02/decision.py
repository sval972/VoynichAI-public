"""E2388 r02 outcome and support definitions. All inputs to grading come from sealed records."""
from collections import Counter


def overlap_flags(raw, reference_works, fit_bodies, catalog, location):
    flags={name:bool(raw and raw in book) for name,book in zip(("in_virgil","in_aquinas"),reference_works,strict=True)}
    flags["in_fit"]=bool(raw and any(raw in body for body in fit_bodies))
    flags["library_elsewhere"]=False
    if raw:
        for p in catalog:
            offset=p.body.find(raw)
            if offset < 0:
                continue
            if (p.witness,p.address,offset)!=location or p.body.find(raw,offset+1)>=0:
                flags["library_elsewhere"]=True
                break
    return flags


def grade_trial(row, decision, truth):
    letters=row["letters"]
    flags=truth["flags"]
    clean=not any(flags.values())
    address=truth["kind"]=="present" and row["address"]==truth["address"]
    forecast_right=all(x==y for x,y in zip(letters,truth["truth"],strict=True))
    accepted=decision["accepted"]
    correct=accepted and address and forecast_right
    definite=[x==y and ok for x,y,ok in zip(letters,truth["truth"],decision["independently_readable"],strict=True)]
    # Availability depends on source membership, geometry and source overlap only.
    opportunity=truth["kind"]=="present" and clean and row["prefix_length"]>0 and len(letters)==3
    return dict(offers=1, **flags,clean=clean,clean_opportunity=opportunity,
                correct_address=address,correct_accepted=correct,clean_correct=correct and opportunity,
                false_accepted=accepted and not correct,wrong_forecast_on_accepted_address=accepted and address and not forecast_right,
                abstained=not accepted,unmapped_prefix=bool(row.get("missing_fit")),
                unmapped_future=decision["unmapped_future"],unique_work=row["work"] is not None,
                unique_passage=row["address"] is not None,unique_location=row["location"] is not None,
                correct_location=truth["kind"]=="present" and row["location"]==truth["location"],
                candidates=row["candidates"],forecasted=sum(x is not None for x in letters),
                wrong_forecasts=sum(x is not None and x!=y for x,y in zip(letters,truth["truth"])),
                verified_letters=[x for x,ok in zip(letters,definite,strict=True) if ok],
                words_available=len(truth["spans"]),words_verified=sum(address and s in row["word_spans"]
                    and all(definite[slice(*s)]) for s in truth["spans"]))


def adjudicate(trials):
    """One manuscript. False calls include negatives and every overlap stratum."""
    def ids(method,field):
        return {i for i,t in trials[method].items() if t[field]}
    f,o,b="fitted","oracle","prefix_only"
    support=ids(o,"clean_opportunity")
    if any(ids(m,"clean_opportunity")!=support for m in (f,b)):
        raise ValueError("Geometry/support changed across readers")
    fitted,oracle,base=(ids(m,"clean_correct") for m in (f,o,b))
    ff,of=ids(f,"false_accepted"),ids(o,"false_accepted")
    return dict(clean_opportunities=len(support),insufficient_support=len(support)<2,
                fitted_clean=len(fitted),oracle_clean=len(oracle),prefix_only_clean=len(base),
                oracle_lacks_two_clean_correct=len(oracle)<2,
                shared_false=sorted(ff & of),fitted_only_false=sorted(ff-of),oracle_only_false=sorted(of-ff),
                fitted_missed_oracle_correct=sorted(oracle-fitted),
                advance=len(support)>=2 and len(fitted)>=2 and len(fitted)>len(base) and not ff)
