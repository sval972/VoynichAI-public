from src.statistics import exclusive_rank_transfer as study


def test_exclusive_rows_and_no_fit_leakage():
    group,page="f2","f2r"
    def frame(n,text):
        return dict(group=group,page=page,locus=page+"."+str(n),text=text)
    def fg(n,forms):
        return dict(key=(page,page+"."+str(n)),group=group,disposition="ACCEPT",words=forms)
    views={"ZL_EVA":dict(frames=[frame(1,"a b"),frame(2,"c d")]),"IT_EVA":dict(frames=[frame(1,"e f"),frame(3,"topic"),frame(4,"word other")])}
    profile=dict(source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE",protected_access=False,views=views)
    ledger=[fg(i,["AX","AY"]) for i in range(1,5)]
    training,targets,dispositions=study.select(ledger,profile,{group:dict(split="train",pages=[page])},True)
    assert len(training[group,page])==1
    assert set(targets["ZL_EVA"])=={(page,page+".2")}
    assert set(targets["IT_EVA"])=={(page,page+".4")}
    assert [r[-1] for r in dispositions["IT_EVA"]]==[False,True]
    # Everything in the same physical group, hence the fold-specific training is empty.
    result=study.evaluate(group,training,targets["ZL_EVA"],0,True)
    assert result["training_types"]==0 and all(r[5] and r[8] is None and r[11] is None for r in result["records"])
    assert study.report({})["ONLY_UNSEEN"]["status"]=="INSUFFICIENT_SUPPORT"
