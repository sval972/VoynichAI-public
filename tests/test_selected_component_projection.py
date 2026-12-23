from io import BytesIO
import unittest
from src.corpus.train_copy_projection import project_training_copy

def stream(body):return BytesIO(b'COPY digipal_graphcomponent (id, graph_id, component_id) FROM stdin;\n'+body+b'\\.\n')

class Cases(unittest.TestCase):
    def test_excluded_poison(self):
        r=project_training_copy(stream(b'\xff\t99\t\xff\n1\t7\t2\n'),'digipal_graphcomponent',['id','graph_id','component_id'],'graph_id',{'7'});self.assertEqual([x['fields'] for x in r['rows']],[dict(id='1',graph_id='7',component_id='2')])
    def test_selected_poison(self):
        with self.assertRaises(UnicodeDecodeError):project_training_copy(stream(b'1\t7\t\xff\n'),'digipal_graphcomponent',['id','graph_id','component_id'],'graph_id',{'7'})
    def test_explicit_empty_target(self):self.assertEqual(project_training_copy(stream(b''),'digipal_graphcomponent',['id','graph_id','component_id'],'graph_id',{'7'})['rows'],[])

if __name__=='__main__':unittest.main()
