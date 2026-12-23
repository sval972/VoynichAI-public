import unittest,hashlib,random
from src.statistics.trajectory_sampling import trajectory_draw
class TestTrajectory(unittest.TestCase):
 def test_replay(self):
  a=trajectory_draw('BASE',19,55,0,'fit',1000,512);self.assertEqual(a,trajectory_draw('BASE',19,55,0,'fit',1000,512));self.assertEqual(len(set(a['indices'])),512);self.assertEqual(a['indices'],sorted(a['indices']))
 def test_namespace(self):
  a=trajectory_draw('NO_SPECIAL',55,19,15,'evaluation',900,64);seed=int.from_bytes(hashlib.sha256(b'E108-v1|NO_SPECIAL|55|19|15|evaluation').digest()[:16],'big');self.assertEqual(a['seed'],seed);self.assertEqual(a['indices'],sorted(random.Random(seed).sample(range(900),64)))
 def test_roles_and_directions(self):
  aa=[trajectory_draw(v,a,b,0,r,1000,512 if r=='fit' else 64)['seed'] for v in ['BASE','NO_SPECIAL'] for a,b in [(19,55),(55,19)] for r in ['fit','evaluation']];self.assertEqual(len(set(aa)),8)
 def test_invalid(self):
  for args in [('BASE',19,19,0,'fit',1000,512),('BASE',19,55,16,'fit',1000,512),('BASE',19,55,0,'fit',500,512),('BASE',19,55,0,'evaluation',1000,512)]:
   with self.assertRaises(ValueError):trajectory_draw(*args)
if __name__=='__main__':unittest.main()
