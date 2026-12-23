from src.statistics import native_ending_agreement as study


def test_no_second_first_word_removal_no_mask_or_invalid_record_bridge():
    roster={"f"+str(i):dict(split="train",pages=["f"+str(i)+"r"]) for i in (1,2,3,4,111)}
    folds=dict(folds={g:i for i,g in enumerate(roster)})
    cases=[("f1","f1r.1",["prex","stema"]),("f111","f111r.14",["prey","stemb"]),
           ("f2","f2r.1",["prex","?","stema"])]
    fg=[dict(group=g,key=[g+"r",k],words=w,disposition="ACCEPT") for g,k,w in cases]
    frames=[dict(group=g,page=g+"r",locus=k,text=" ".join(w)) for g,k,w in cases]
    profile=dict(source_role="DERIVED_TRAIN_PRODUCTIVE_PROFILE_HURDLE",protected_access=False,
                 views={v:dict(frames=frames) for v in study.VIEWS[:2]})
    panels,_,log=study.project(fg,profile,roster,folds)
    for v,modes in panels.items():
        assert log[v]["masked"]==log[v]["outside_alphabet_record"]==1
        for groups in modes.values():
            edge,=groups["f1"]
            assert edge.word=="stema" and edge.left=="prex" and edge.final
            assert not edge.lemma and not edge.linked
    assert log["common"]==[("f1","f1r","f1r.1")]
