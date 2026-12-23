from src.statistics.page_clue_assignment import fold,summarize


def test_identity_disjoint_and_no_signal():
    groups={f"f{i}":i%5 for i in range(20)}
    for mode in ('complement','stable','flat'):
        src={}
        dst={}
        for i,g in enumerate(groups):
            p=g+"r"
            for j in range(8):
                k=(g,p,p+"."+str(j+1))
                words=[(i+j)%6,i%6]
                if mode=="stable":
                    words=[(i+(j%2))%6]
                src[k]=["a"+str(w) for w in words]
                dst[k]=["y" if mode=="flat" else "b"+str(w) for w in words]
        books={"FG_FSG":src,"IT_EVA":dst}
        rows=[fold(books,groups,"IT_EVA",i,True,i) for i in range(5)]
        assert all(r["supported"] for r in rows)
        for i,r in enumerate(rows):
            assert len({g for g,p in r["pages"]})==12
            for (g,p),(first,second) in zip(r["pages"],r["halves"]):
                assert groups[g]!=i and set(first).isdisjoint(second) and len(first)==len(second)
        stats=summarize(rows)
        assert stats["0_same"]["groups"]==20
        if mode=="flat":
            assert stats["0_disjoint"]["accuracy"]==.5 and not stats["0_same"]["passes"]
        elif mode=="complement":
            assert stats["0_same"]["accuracy"]>.9 and stats["0_disjoint"]["accuracy"]<.5
        else:
            assert stats["0_same"]["accuracy"]>.7 and stats["0_disjoint"]["accuracy"]>.6
