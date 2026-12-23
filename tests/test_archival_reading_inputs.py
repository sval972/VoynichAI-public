import unittest

import cv2
import numpy as np

from tools.reeds_dispute_marginals import stream
from tools.suriano_located_match import extract
from tools.suriano_mark_test import distance

class ArchivalInputs(unittest.TestCase):
    def test_space_elimination_and_undefined_sign(self):
        self.assertEqual(stream('om','GC'),stream('o.m','GC'))
        self.assertEqual(stream('o,m','GC'),stream('o.iin','IT'))
        self.assertIsNone(stream('o7','GC'))

    def test_ligature_only_supplies_unspaced_rendering(self):
        self.assertEqual(stream('C','GC'),stream('e.e','IT'))

    def test_silhouette_and_unknowns(self):
        canvas=np.full((170,180),228,dtype='uint8')
        cv2.rectangle(canvas,(72,70),(107,91),45,3)
        cropped=extract(canvas,(90,80))
        self.assertIsNotNone(cropped)
        self.assertIsNone(extract(canvas,None))
        self.assertIsNone(extract(canvas,(4,4)))
        self.assertEqual(distance(cropped,cropped),0.0)
        diagonal=np.eye(32,dtype='uint8')
        self.assertGreater(distance(diagonal,cropped),0)
        self.assertAlmostEqual(distance(diagonal,cropped),distance(cropped,diagonal))

if __name__=='__main__':
    unittest.main()

