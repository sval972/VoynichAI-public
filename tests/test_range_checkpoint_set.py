import unittest
from src.corpus.range_checkpoint_set import reconcile


class RangeCheckpointSetTests(unittest.TestCase):
    def record(self,i,plan):
        a,b=plan[i];return dict(index=i,start=a,end=b,bytes=b-a+1,sha256='a'*64)
    def test_out_of_order_hole(self):
        plan=[(0,3),(4,5),(6,7)];r=reconcile(plan,[self.record(2,plan),self.record(0,plan)]);self.assertEqual((r['durable_bytes'],r['contiguous_prefix_bytes'],r['complete']),(6,4,False));self.assertEqual(r['missing_indices'],[1])
    def test_complete(self):
        plan=[(0,2),(3,4)];r=reconcile(plan,[self.record(1,plan),self.record(0,plan)]);self.assertTrue(r['complete']);self.assertEqual(r['contiguous_prefix_bytes'],5)
    def test_duplicate(self):
        p=[(0,1)]
        with self.assertRaises(ValueError):reconcile(p,[self.record(0,p),self.record(0,p)])
    def test_invalid_plan(self):
        for p in [[],[(1,2)],[(0,1),(1,2)],[(0,-1)],[(False,1)]]:
            with self.assertRaises(ValueError):reconcile(p,[])
    def test_wrong_record(self):
        p=[(0,1)]
        for key,value in [('index',True),('index',2),('start',1),('end',2),('bytes',1),('sha256','BAD')]:
            r=self.record(0,p);r[key]=value
            with self.assertRaises(ValueError):reconcile(p,[r])
    def test_empty_checkpoints(self):self.assertEqual(reconcile([(0,2)],[])['durable_bytes'],0)
    def test_exhaustive_masks(self):
        for n in range(1,9):
            p=[(2*i,2*i+1) for i in range(n)]
            for mask in range(1<<n):
                r=reconcile(p,[self.record(i,p) for i in range(n-1,-1,-1) if mask>>i&1]);self.assertEqual(r['durable_bytes'],2*mask.bit_count());first=next((i for i in range(n) if not mask>>i&1),n);self.assertEqual(r['contiguous_prefix_bytes'],2*first);self.assertEqual(r['complete'],mask==(1<<n)-1)


if __name__=='__main__':unittest.main()
