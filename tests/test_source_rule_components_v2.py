"""Additive fixture repair: mutate the selected table, not an earlier script."""
from tests.test_source_rule_components import TestSourceRuleComponents as Base
from src.corpus.source_sound_lexer import parse_tables

class TestSourceRuleComponents(Base):
    def test_unsupported_row(self):
        before,selected=self.text.split('pub const IAST:',1)
        mutated=selected.replace('(A, "a"),','(A, execute()),',1)
        self.assertNotEqual(selected,mutated)
        with self.assertRaises(ValueError):parse_tables(before+'pub const IAST:'+mutated)
