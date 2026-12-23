from io import BytesIO
import copy,unittest
from src.corpus.selected_taxonomy_projection import project,index_exact,references,join

def sample(table='x',columns='id, name',body=b'1\tvalue\n'):
    return BytesIO(('COPY '+table+' ('+columns+') FROM stdin;\n').encode()+body+b'\\.\n')

class Cases(unittest.TestCase):
    def test_quoted_unselected_poison(self):
        p=project(sample(columns='id, "default", name',body=b'1\t\xff\tx\n'),'x',['id','name'],{'1'});self.assertEqual(p['rows'][0]['fields'],dict(id='1',name='x'))
    def test_excluded_poison(self):
        p=project(sample(body=b'9\t\xff\n1\tx\n'),'x',['id','name'],{'1'});self.assertEqual(len(p['rows']),1)
    def test_selected_poison(self):
        with self.assertRaises(UnicodeDecodeError):project(sample(body=b'1\t\xff\n'),'x',['id','name'],{'1'})
    def test_other_table_poison(self):
        s=BytesIO(sample(table='z',body=b'1\t\xff\n').read()+sample().read());self.assertEqual(len(project(s,'x',['id','name'],{'1'})['rows']),1)
    def test_other_quoted_column_refused(self):
        with self.assertRaises(ValueError):project(sample(columns='id, "name"'),'x',['id','name'],{'1'})
    def test_duplicate_alias_refused(self):
        with self.assertRaises(ValueError):project(sample(columns='id, default, "default", name',body=b'1\tx\tx\tx\n'),'x',['id','name'],{'1'})
    def test_default_selection_refused(self):
        with self.assertRaises(ValueError):project(sample(columns='id, "default"'),'x',['id','default'],{'1'})
    def test_escaped_identity(self):
        p=project(sample(body=b'\\061\tx\n'),'x',['id','name'],{'1'});self.assertEqual(p['rows'][0]['fields']['id'],'1')
    def test_missing_identity(self):
        with self.assertRaises(ValueError):index_exact(project(sample(),'x',['id','name'],{'1','2'}),{'1','2'})
    def test_duplicate_identity(self):
        with self.assertRaises(ValueError):index_exact(project(sample(body=b'1\tx\n1\ty\n'),'x',['id','name'],{'1'}),{'1'})
    def test_null_reference(self):
        p=project(sample(columns='id, ref',body=b'1\t\\N\n'),'x',['id','ref'],{'1'})
        with self.assertRaises(ValueError):references(p,'ref')
    def test_join_unicode_preserved(self):
        data={}
        for table,cols,body,ids in [('digipal_graph',['id','idiograph_id'],b'1\t2\n',{'1'}),('digipal_idiograph',['id','allograph_id'],b'2\t3\n',{'2'}),('digipal_allograph',['id','name','character_id'],'3\te\u0301\t4\n'.encode(),{'3'}),('digipal_character',['id','name'],'4\t\u00e9\n'.encode(),{'4'})]:data[table]=project(sample(table,', '.join(cols),body),table,cols,ids)
        result=join([dict(id='7',image_id='210',graph_id='1')],data)[0];self.assertEqual(result['allograph_name'],'e\u0301');self.assertEqual(result['character_name'],'\u00e9')
        with self.assertRaises(ValueError):join([dict(id='7',image_id='99',graph_id='1')],data)

if __name__=='__main__':unittest.main()
