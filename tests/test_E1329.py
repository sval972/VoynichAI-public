import unittest

from tests.test_E1328 import row
from tools import E1329 as s


class SameFaceAdditionTests(unittest.TestCase):
    def test_retains_shared_lines_and_adds_every_same_face_line(self):
        shared = [row(1,'f1r','a'),row(2,'f1r','b'),row(3,'f1v','c')]
        extra = [row(4,'f1r','d'),row(5,'f1r','e'),row(6,'f1v','f')]
        outside = [row(7,'f1x','g'),row(8,'f2r','h','f2',1)]
        own = shared+extra+outside
        results = [s.select(shared, own[::-1] if audit else own, audit) for audit in (False,True)]
        self.assertEqual(*results)
        chosen, ledger = results[0]
        self.assertEqual(chosen,shared[:2]+extra[:2]+shared[2:]+extra[2:])
        self.assertEqual(ledger['additions'],3)
        self.assertEqual(ledger['faces_changed'],2)
        self.assertEqual(ledger['outside_lines'],2)
        self.assertFalse(ledger['passes'])

    def test_decision_requires_two_witnesses_and_explicit_equivalence(self):
        up = dict(mean=.25,low=.1,high=.4)
        narrow = dict(mean=.01,low=-.1,high=.13)
        wide = dict(mean=.01,low=-.2,high=.22)
        self.assertEqual(s.decide(dict.fromkeys(s.VIEWS,up)),'SAME_FACE_ADDITION_INCREASES_CONTINUATION')
        self.assertEqual(s.decide(dict.fromkeys(s.VIEWS,narrow)),'WITHIN_SAME_FACE_ADDITION_MARGIN')
        self.assertEqual(s.decide(dict(zip(s.VIEWS,(narrow,wide)))),'UNRESOLVED')


if __name__=='__main__':
    unittest.main()
