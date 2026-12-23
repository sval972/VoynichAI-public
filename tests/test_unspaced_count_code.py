from src.statistics import unspaced_count_code as study


def test_count_code_recovers_multiletter_codes_without_word_boundaries():
    xs=['AAA','BBB','CCC','ABC','AB','BBC','AAC']
    key={'A':'ba','B':'k','C':'s'}
    ys=[''.join(key[c] for c in s) for s in xs]
    for audit in (False,True):
        t=study.train(xs,ys,audit)
        assert t['losses'][-1]==0 and t['bag']=={'A':'ab','B':'k','C':'s'}
        assert t['paired']==key


def test_equal_multiplicities_do_not_identify_inside_order():
    x=['AA','BB','AB','BA','AAA','BBB']
    y=['abab','baba','abba','baab','ababab','bababa']
    r=study.train(x,y,True)
    assert r['bag']=={'A':'ab','B':'ab'}
    assert r['mono']['A']==r['mono']['B']
    assert r['paired']=={'A':'ab','B':'ba'}


def test_wrong_loci_keep_every_training_target_width():
    ys=['a','bb','c','dd','ee','ffff']
    idx=study.wrong_order(ys)
    assert sorted(idx)==list(range(len(ys))) and [len(ys[i]) for i in idx]==list(map(len,ys))
    assert sum(i!=j for i,j in enumerate(idx))==5
    assert study.render('ABC',{'A':'x','B':'y'}) is None


def test_count_ridge_rounding_and_dense_planted_code():
    import numpy as np
    a=np.eye(2,dtype=np.int64)
    y=np.array([[1,3],[5,7]])
    assert study.ridge_start(a,y).tolist()==[[0,2],[2,4]]
    rng=np.random.default_rng(2308)
    a=rng.integers(4,10,size=(80,5))
    key=np.array([[1,1,0],[0,1,0],[0,0,1],[0,2,0],[2,0,0]])
    y=a@key
    learned,losses=study.fit_counts(a,y,True)
    assert np.array_equal(learned,key) and losses[-1]==0
