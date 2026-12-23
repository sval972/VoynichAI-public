from io import BytesIO
import json,unittest
from src.corpus.train_copy_projection import project_training_copy
from src.imaging.annotation_geometry_probe_v2 import inspect_geometry

def polygon(ring=None):return json.dumps(dict(type='Polygon',coordinates=[ring or [[1,1],[3,1],[3,4],[1,1]]]))

class Tests(unittest.TestCase):
    def test_nonTRAIN_poison(self):
        p=b'COPY digipal_annotation (id, image_id, geo_json) FROM stdin;\n1\t99\t\xff\n2\t1\t{}\n\\.\n';r=project_training_copy(BytesIO(p),'digipal_annotation',['id','image_id','geo_json'],'image_id',{'1'});self.assertEqual([x['fields']['id'] for x in r['rows']],['2'])
    def test_TRAIN_poison_refuses(self):
        with self.assertRaises(UnicodeDecodeError):project_training_copy(BytesIO(b'COPY digipal_annotation (id, image_id, geo_json) FROM stdin;\n1\t1\t\xff\n\\.\n'),'digipal_annotation',['id','image_id','geo_json'],'image_id',{'1'})
    def test_polygon(self):self.assertEqual(inspect_geometry(polygon(),'0',10,10)['status'],'FINITE_CLOSED_RING_CANDIDATE')
    def test_feature(self):
        p=json.dumps(dict(type='Feature',properties=dict(ignored=True),geometry=json.loads(polygon())));self.assertEqual(inspect_geometry(p,'0',10,10)['bbox'],[1,1,3,4])
    def test_bad_json(self):self.assertEqual(inspect_geometry('{','0',10,10)['status'],'REFUSED_SERIALIZATION')
    def test_open_ring(self):self.assertEqual(inspect_geometry(polygon([[1,1],[3,1],[3,4],[1,2]]),'0',10,10)['reason'],'OPEN_RING')
    def test_short_ring(self):self.assertEqual(inspect_geometry(polygon([[1,1],[3,4],[1,1]]),'0',10,10)['reason'],'RING_SIZE')
    def test_holes(self):
        p=json.dumps(dict(type='Polygon',coordinates=[[[1,1],[3,1],[3,4],[1,1]]]*2));self.assertEqual(inspect_geometry(p,'0',10,10)['reason'],'UNSUPPORTED_RING_COUNT')
    def test_nonfinite_bool(self):
        for x in [True,float('nan'),float('inf')]:self.assertTrue(inspect_geometry(polygon([[x,1],[3,1],[3,4],[x,1]]),'0',10,10)['status'].startswith('REFUSED'))
    def test_degenerate(self):self.assertEqual(inspect_geometry(polygon([[1,1],[1,2],[1,3],[1,1]]),'0',10,10)['reason'],'DEGENERATE_BOUNDS')
    def test_positive_range(self):self.assertEqual(inspect_geometry(polygon(),'0',10,10)['candidate_ranges'],['DECLARED_POSITIVE_XY_RECTANGLE'])
    def test_negative_range(self):
        r=inspect_geometry(polygon([[1,-1],[3,-1],[3,-4],[1,-1]]),'0',10,10);self.assertEqual(r['candidate_ranges'],['DECLARED_NEGATIVE_Y_RECTANGLE'])
    def test_unit_range_ambiguous(self):
        r=inspect_geometry(polygon([[.1,.1],[.3,.1],[.3,.4],[.1,.1]]),'0',10,10);self.assertEqual(len(r['candidate_ranges']),2)
    def test_rotation(self):
        for r in [None,True,'nan','inf']:self.assertEqual(inspect_geometry(polygon(),r,10,10)['status'],'REFUSED_GEOMETRY')
        self.assertEqual(inspect_geometry(polygon(),'30',10,10)['rotation_numeric'],30)
    def test_explicit_gate_required(self):
        with self.assertRaises(ValueError):project_training_copy(BytesIO(b''),'x',['id'],'image_id',{'1'})

if __name__=='__main__':unittest.main()
