from collections import defaultdict
from fractions import Fraction
from itertools import permutations
import unittest

from tools import E1346 as study


class AdjacentRepeatTests(unittest.TestCase):
    def test_tail_inventory_against_all_orderings(self):
        line = "zz ab ab ac xyz xyz ad"
        reference = study.line_counts(line, False)
        self.assertEqual(reference, study.line_counts(line, True))
        self.assertEqual(reference[:3], (5,3,2))
        tail = line.split()[1:]
        options = [p for p in permutations(tail) if tuple(map(len,p))==tuple(map(len,tail))]
        counts = [sum(a==b for a,b in zip(p,p[1:])) for p in options]
        self.assertEqual(reference[3], Fraction(sum(counts),len(counts)))
        self.assertEqual(study.line_counts("aa aa aa",False), (1,1,1,Fraction(1),0))

    def test_generated_identity_and_short_attempts(self):
        v,m = study.base.VIEWS[0], study.MODELS[0]
        identity = dict(source_index=1,locus="owned.1",page="owned",group="g",fold=0)
        packet = dict(configuration=v,model=m,fold=0,rep=0,seed=study.seed(0,0,0,0),
                      accepted=1,rejected=1,records=[dict(identity,attempts=["aa aa","aa aa bb"])])
        target = {1:tuple(identity[k] for k in study.IDENTITY)}
        groups = defaultdict(lambda: [0]*6)
        self.assertEqual(study.append_packet(packet,v,m,0,0,target,groups,True), 1)
        self.assertEqual(study.finish(groups)["raw"],0)
        packet["records"][0]["locus"] = "other"
        with self.assertRaises(AssertionError):
            study.append_packet(packet,v,m,0,0,target,groups,True)

    def test_complete_ensemble_and_decomposition_decisions(self):
        cohorts = [dict(raw=4.,inventory=3.,allocation=1.)]*39
        obs = dict(raw=7.,inventory=6.,allocation=1.)
        result = study.compare(obs,cohorts)
        self.assertEqual(study.decide([result,result]),"INVENTORY_LINKED_UNDERPRODUCTION")
        obs = dict(raw=7.,inventory=3.,allocation=4.)
        result = study.compare(obs,cohorts)
        self.assertEqual(study.decide([result,result]),"ALLOCATION_LINKED_UNDERPRODUCTION")
        with self.assertRaises(ValueError):
            study.compare(obs,cohorts[:-1])

    def test_source_inventory_has_exact_checkpoint_paths(self):
        paths = study.paths()
        self.assertEqual(len(paths),780)
        self.assertEqual(len({p for *_,p in paths}),780)
