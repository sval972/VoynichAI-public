import unittest
from tools.E291_control_spec import proposals_and_rules
class InventoryTests(unittest.TestCase):
    def build(self,counts):return proposals_and_rules(0,'CONTROL',['x','y'],counts)
    def test_absent_units_abstain(self):self.assertTrue(all(r['status']=='ABSTAIN' for r in self.build({})[0]))
    def test_unit_total_below_floor_abstains(self):self.assertEqual(self.build({('x','a'):.099})[0][0]['status'],'ABSTAIN')
    def test_exact_total_floor_eligible(self):self.assertEqual(self.build({('x','a'):.1})[0][0]['spelling'],'a')
    def test_lexical_exact_count_tie(self):self.assertEqual(self.build({('x','b'):1.,('x','a'):1.})[0][0]['spelling'],'a')
    def test_top1_kept_when_individual_below_floor(self):
        p,r=self.build({('x','a'):.06,('x','b'):.05});self.assertEqual(len(r[0]['rules']),1);self.assertEqual(r[1]['rules'],r[0]['rules'])
    def test_three_rule_cap_and_nested_inventory(self):
        p,r=self.build({('x','a'):5.,('x','b'):4.,('x','c'):3.,('x','d'):2.});self.assertEqual([x['spelling'] for x in r[1]['rules']],['a','b','c']);self.assertTrue(all(x in r[1]['rules'] for x in r[0]['rules']))
    def test_additional_spellings_require_individual_floor(self):
        p,r=self.build({('x','a'):1.,('x','b'):.1,('x','c'):.099});self.assertEqual([x['spelling'] for x in r[1]['rules']],['a','b'])
    def test_all_alternatives_retained_beyond_rule_cap(self):self.assertEqual(len(self.build({('x',str(i)):1. for i in range(5)})[0][0]['alternatives']),5)
if __name__=='__main__':unittest.main()
