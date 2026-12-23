"""Owned complete local mask and outcome checks."""

from itertools import product

from src.statistics import disputed_cut_identifiability as model


def qualify():
    cases = [(['a','bc','de'],['abc','de'],(0,3,1,'abc')),
             (['g','a','bc','d'],['g','abc','d'],(1,4,2,'abc')),
             (['g','a','bc'],['g','abc'],(1,4,2,'abc'))]
    for i,o,expected in cases:
        assert model.extract(i,o)==model.extract(i,o,True)==expected
    text = 'abcd'
    words = [text,'a','bcd','ab','cd','abc','d']
    outcome = set()
    for flags in product((False,True),repeat=len(words)):
        vocabulary = {w for w,v in zip(words,flags,strict=True) if v}
        legal = model.legal_offsets(text,vocabulary.__contains__)
        assert legal==model.legal_offsets(text,vocabulary.__contains__,True)
        expected = [i for i,parts in enumerate(((text,),('a','bcd'),('ab','cd'),('abc','d')))
                    if set(parts)<=vocabulary]
        assert legal==expected
        result = model.classify(legal,2)
        assert result['identifies_recorded']==(expected in ([0],[2]))
        outcome.add(result['disposition'])
    assert len(outcome)==5 and model.classify([1],2)['disposition']=='OTHER_ONLY'
    return dict(status='PASS',source_payload_reads=0,exhaustive_acceptance_patterns=128,
                all_five_outcomes=True,edge_and_interior_intervals=True,unique_unrecorded_refused=True)
