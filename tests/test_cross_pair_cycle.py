from tools.cross_pair_cycle import events,make,scramble_indices,rng_for


def test_unknown_ends_state_and_same_word_updates():
    page=[[[1,2],[9],[3],[1],[],[8],[2]],[[3],[9],[1]]]
    assert [(a,b) for a,b,_ in events(page,(1,2,3))]==[(2,3),(3,1)]


def test_hidden_offset_and_matched_geometry():
    for n in range(1,20):
        for size in (2,3):
            for seed in range(8):
                assert sorted(scramble_indices(n,size,rng_for(seed,"test")))==list(range(n))
    latent={"train":[[["aa","bc","da","c","ba","c","ab"]]]}
    ids={"a":0,"b":1,"c":2,"d":3}
    def anonymous(book):
        return [[0 if v in (0,4,5) else v for v in w] for w in book["train"][0][0]]
    expected=anonymous(make(latent,ids,"a",ids,[0,4,5],1,"cycle"))
    for mode in ("noisy","independent","pair2","pair3"):
        assert anonymous(make(latent,ids,"a",ids,[0,4,5],1,mode))==expected
