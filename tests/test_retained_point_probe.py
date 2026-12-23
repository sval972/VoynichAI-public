import copy,unittest
from src.corpus.retained_point_probe import admit_metadata,evaluate_point
from src.corpus.spatial_components import measure

def metadata():
    s={'f85_f86':dict(split='train',pages=['f86v5'])}
    m={'mappings':[dict(slot='P2',page='f86v5',locus_id='f86v5.27',documented_surfaces={'f86v5':dict(split='train',folio_group='f85_f86')})]}
    r=[dict(name='P2_context',slot='P2',path='data/images/E034/P2_context.png',box=[330,2020,2180,2250]),
       dict(name='P2_detail',slot='P2',path='data/images/E034/P2_detail.png',box=[1810,2075,2085,2195])]
    return s,m,r
def image(points=((10,10),(11,10),(10,11),(11,11))):
    g=[[255]*20 for _ in range(32)]
    for y in range(4,24):
        for x in range(4,8):g[y][x]=0
    for x,y in points:g[y][x]=0
    return g
def annotation():return dict(source_origin=[1810,2075],reference_hint_detail=[4,4,8,24],point_hint_detail=[10,10,12,12])

class RetainedPointTests(unittest.TestCase):
    def test_train_fixed_case_passes(self):self.assertEqual(set(admit_metadata(*metadata())),{'P2_context','P2_detail'})
    def test_protected_unknown_or_missing_ownership_refused(self):
        for role in ['validation','test','unknown',None]:
            s,m,r=metadata();s['f85_f86']['split']=role
            with self.assertRaises(ValueError):admit_metadata(s,m,r)
        s,m,r=metadata();s.clear()
        with self.assertRaises(ValueError):admit_metadata(s,m,r)
    def test_disagreement_page_and_duplicate_cases_refused(self):
        s,m,r=metadata();m['mappings'][0]['documented_surfaces']['f86v5']['split']='test'
        with self.assertRaises(ValueError):admit_metadata(s,m,r)
        s,m,r=metadata();s['f85_f86']['pages']=[]
        with self.assertRaises(ValueError):admit_metadata(s,m,r)
        s,m,r=metadata();m['mappings']*=2
        with self.assertRaises(ValueError):admit_metadata(s,m,r)
    def test_wrong_path_and_containment_refused(self):
        s,m,r=metadata();r[1]['path']='../outside.png'
        with self.assertRaises(ValueError):admit_metadata(s,m,r)
        s,m,r=metadata();r[1]['box']=[1810,2075,2300,2195]
        with self.assertRaises(ValueError):admit_metadata(s,m,r)
    def test_point_geometry_positive_and_source_origin(self):
        a=annotation();r=evaluate_point(measure(image(),128),a)
        self.assertTrue(r['pass_all']);self.assertEqual(r['point_relative_xy'],[1.75,0.35]);self.assertEqual(r['point_function'],'UNKNOWN')
    def test_extra_candidates_retained_without_changing_matching_point(self):
        g=image()
        for y in (27,28):
            for x in (16,17):g[y][x]=0
        r=evaluate_point(measure(g,128),annotation())
        self.assertTrue(r['pass_all']);self.assertEqual(len(r['extra_candidate_ids']),1)
    def test_missing_and_fragmented_point_fail(self):
        a=annotation();self.assertFalse(evaluate_point(measure(image(()),128),a)['pass_all'])
        a['point_hint_detail']=[10,10,12,16]
        points=[(x,y) for y in [10,11,14,15] for x in [10,11]]
        r=evaluate_point(measure(image(points),128),a);self.assertEqual(len(r['matching_candidate_ids']),2);self.assertFalse(r['pass_all'])
    def test_below_minimum_or_above_size_limit_not_point_candidate(self):
        for points in [[(10,10)],[(x,y) for x in range(10,15) for y in range(10,15)]]:
            a=annotation();a['point_hint_detail']=[9,9,16,16]
            self.assertIn('POINT_MATCH_COUNT',evaluate_point(measure(image(points),128),a)['failures'])
    def test_reference_hint_and_height_failures(self):
        m=measure(image(),128);a=annotation();a['reference_hint_detail']=[0,0,1,1]
        self.assertIn('REFERENCE_HINT_IOU',evaluate_point(m,a)['failures'])
        a=annotation();m['body_height']=19
        self.assertIn('REFERENCE_HEIGHT',evaluate_point(m,a)['failures'])
    def test_point_below_reference_is_not_rightward(self):
        a=annotation();a['point_hint_detail']=[4,27,6,29]
        r=evaluate_point(measure(image([(x,y) for x in (4,5) for y in (27,28)]),128),a)
        self.assertIn('POINT_NOT_RIGHT_OF_REFERENCE',r['failures'])
    def test_empty_reference_and_input_immutability(self):
        m=measure([[255]*20 for _ in range(32)],128);a=annotation();before=copy.deepcopy((m,a))
        r=evaluate_point(m,a);self.assertIn('NO_REFERENCE',r['failures']);self.assertEqual((m,a),before)

if __name__=='__main__':unittest.main()
