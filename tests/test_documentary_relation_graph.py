import unittest
from copy import deepcopy
from src.corpus.documentary_relation_graph import relation_summary

def obj(identifier,names,taxon='Alpha beta',qualifier='asserted',group=None,gq=None,count=1):
    return dict(id=identifier,literal_labels=[dict(verbatim=n) for n in names],literal_label_supplied=bool(names),author_taxon=taxon,author_taxon_qualifier=qualifier,author_cultivar_group=group,author_group_qualifier=gq,minimum_plant_instances=count,manuscript_as_stated='same exposed work',subobject_interpretations=[])
class DocumentaryGraphTests(unittest.TestCase):
    def run_summary(self,*objects):return relation_summary(dict(objects=list(objects)))
    def test_empty(self):self.assertEqual(self.run_summary()['relations'],0)
    def test_unnamed_not_inferred(self):
        r=self.run_summary(obj('a',[]));self.assertEqual(r['unnamed_relations'],1);self.assertEqual(r['exact']['certain_species_name_to_taxa'],{})
    def test_same_name_different_taxa(self):
        r=self.run_summary(obj('a',['xyxy']),obj('b',['xyxy'],'Gamma delta'));self.assertEqual(r['exact']['names_with_multiple_certain_species'],['xyxy'])
    def test_casefold_keeps_originals(self):
        r=self.run_summary(obj('a',['Ab']),obj('b',['ab'],'Gamma delta'));self.assertEqual(r['exact']['names_with_multiple_certain_species'],[]);self.assertEqual(r['casefold_only']['original_variants']['ab'],['Ab','ab']);self.assertEqual(r['casefold_only']['names_with_multiple_certain_species'],['ab'])
    def test_no_diacritic_stemming(self):
        r=self.run_summary(obj('a',['á']),obj('b',['a'],'Gamma delta'));self.assertEqual(r['casefold_only']['names_with_multiple_certain_species'],[])
    def test_uncertain_species_not_hardened(self):
        r=self.run_summary(obj('a',['x']),obj('b',['x'],'Gamma delta','appears to be'));self.assertEqual(r['exact']['names_with_multiple_certain_species'],[]);self.assertEqual(r['exact']['excluded_from_certain_species_projection'],['b'])
    def test_genus_not_species(self):
        r=self.run_summary(obj('a',['x'],'Alpha'));self.assertEqual(r['exact']['certain_species_taxon_to_names'],{})
    def test_group_uncertainty_separate(self):
        r=self.run_summary(obj('a',['x'],group='Test Group',gq='apparently'));self.assertEqual(r['exact']['certain_species_taxon_to_names']['Alpha beta']['x'],['a']);self.assertEqual(r['qualified_group_relations'],['a']);self.assertEqual(r['exact']['detailed_name_to_attributed_taxa']['x'][0]['group_qualifier'],'apparently')
    def test_joint_objects_not_independent(self):
        r=self.run_summary(obj('a',['x'],count=2));self.assertEqual((r['relations'],r['label_assignments'],r['minimum_plant_instances']),(1,1,2));self.assertEqual(r['exact']['certain_species_name_to_taxa']['x']['Alpha beta'],['a'])
    def test_multiple_names_same_relation(self):
        r=self.run_summary(obj('a',['x','y']));self.assertEqual(r['multiple_label_relations'],['a']);self.assertEqual(r['exact']['species_with_multiple_names'],['Alpha beta'])
    def test_duplicate_ids_rejected(self):
        with self.assertRaises(ValueError):self.run_summary(obj('a',['x']),obj('a',['y']))
    def test_duplicate_name_and_missing_flag_rejected(self):
        with self.assertRaises(ValueError):self.run_summary(obj('a',['x','x']))
        o=obj('a',['x']);o['literal_label_supplied']=False
        with self.assertRaises(ValueError):self.run_summary(o)
    def test_no_mutation(self):
        a=obj('a',['A']);before=deepcopy(a);self.run_summary(a);self.assertEqual(a,before)
if __name__=='__main__':unittest.main()
