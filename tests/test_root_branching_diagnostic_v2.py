from tests.test_root_branching_diagnostic import TestRootBranchingDiagnostic,rec
from src.statistics.root_branching_diagnostic_v2 import root_rows
class TestRootBranchingDiagnosticV2(TestRootBranchingDiagnostic):
    def test_registered_root_order(self):
        rows=root_rows([rec('b'),rec('ba','R2'),rec('ab'),rec('ba','R1')],[0,1,0],list('ab'),set(),[0,1],('ab','ID','ab'))
        self.assertEqual([(r['word'],r['rule_id']) for r in rows],[('ab','ID'),('ba','R1'),('ba','R2'),('b','ID')]);self.assertEqual([r['ordinal'] for r in rows],list(range(4)))
