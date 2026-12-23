import unittest,copy
from src.corpus.selected_lineage_scope import join_selected

def data():
    annotations=[dict(id='7',image_id='3',graph_id='1'),dict(id='8',image_id='4',graph_id='2')];projections={'digipal_graph':dict(rows=[dict(fields=dict(id='1',idiograph_id='10')),dict(fields=dict(id='2',idiograph_id='10'))]),'digipal_idiograph':dict(rows=[dict(fields=dict(id='10',allograph_id='20'))]),'digipal_allograph':dict(rows=[dict(fields=dict(id='20',character_id='42'))])};return annotations,projections

class Cases(unittest.TestCase):
    def test_shared_lineage(self):
        a,p=data();r=join_selected(a,p,{'3','4'});self.assertEqual([x['character_id'] for x in r],['42','42']);self.assertEqual([x['image_id'] for x in r],['3','4'])
    def test_outside_scope(self):
        a,p=data()
        with self.assertRaises(ValueError):join_selected(a,p,{'3'})
    def test_duplicate_annotation(self):
        a,p=data();a[1]['id']='7'
        with self.assertRaises(ValueError):join_selected(a,p,{'3','4'})
    def test_duplicate_graph(self):
        a,p=data();p['digipal_graph']['rows'].append(copy.deepcopy(p['digipal_graph']['rows'][0]))
        with self.assertRaises(ValueError):join_selected(a,p,{'3','4'})
    def test_missing_graph(self):
        a,p=data();p['digipal_graph']['rows'].pop()
        with self.assertRaises(ValueError):join_selected(a,p,{'3','4'})
    def test_null_character(self):
        a,p=data();p['digipal_allograph']['rows'][0]['fields']['character_id']=None
        with self.assertRaises(ValueError):join_selected(a,p,{'3','4'})

if __name__=='__main__':unittest.main()
