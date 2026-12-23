import unittest
from pathlib import Path
from src.corpus.source_sound_lexer import parse_tables,SoundLexer,string_value,SOUND_KEYS
from src.statistics.source_sandhi_rules import generate_rules
ROOT=Path(__file__).resolve().parents[1];COMMIT='8da2f90bee3ce1c07505fa432fc3729e3f7e02ea'

class TestSourceRuleComponents(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.text=(ROOT/f'literature/raw/E729/{COMMIT}/vidyut-lipi/src/autogen_schemes.rs').read_text(encoding='utf8')
        cls.parsed=parse_tables(cls.text);cls.lexer=SoundLexer(cls.parsed)
        cls.source=(ROOT/f'literature/raw/E728/{COMMIT}/vidyut-sandhi/src/generator.rs').read_text(encoding='utf8');cls.rules=generate_rules(cls.source)
    def word(self,s):return self.lexer.convert_word(s)
    def outputs(self,f,s):return [r['result_literal'] for r in self.rules if r['first']==f and r['second']==s]
    def test_sound_key_count(self):self.assertEqual(len(SOUND_KEYS),50)
    def test_basic_vowels(self):self.assertEqual(self.word('aāiīuūṛṝḷḹeai oau')['status'],'NOT_CONVERTIBLE')
    def test_vowel_units(self):self.assertEqual(self.lexer.convert_components(['a','ā','i','ī','u','ū','ṛ','ṝ','ḷ','ḹ','e','ai','o','au'])['units'],list('aAiIuUfFxXeEoO'))
    def test_aspirate(self):self.assertEqual(self.word('kh')['units'],['K'])
    def test_component_aspirate_not_merged(self):self.assertEqual(self.lexer.convert_components(['k','h'])['units'],['k','h'])
    def test_diphthong(self):self.assertEqual(self.word('ai')['units'],['E'])
    def test_component_diphthong_not_merged(self):self.assertEqual(self.lexer.convert_components(['a','i'])['units'],['a','i'])
    def test_literal_alias(self):self.assertEqual(self.word('r̥')['units'],['f'])
    def test_long_alias(self):self.assertEqual(self.word('r̥̄')['units'],['F'])
    def test_no_normalization(self):self.assertEqual(self.word('a\u0304')['status'],'NOT_CONVERTIBLE')
    def test_no_casefold(self):self.assertEqual(self.word('A')['status'],'NOT_CONVERTIBLE')
    def test_no_passthrough(self):self.assertIsNone(self.word('a🙂')['units']);self.assertEqual(self.word('a🙂')['unknown_offset'],1)
    def test_no_whitespace_drop(self):self.assertEqual(self.word('a i')['status'],'NOT_CONVERTIBLE')
    def test_exact_span(self):
        s='kṣīr̥';r=self.word(s);self.assertEqual(r['status'],'EXACT_LITERAL_CONVERSION');self.assertEqual(''.join(t['literal'] for t in r['tokens']),s)
        for t in r['tokens']:self.assertEqual(s[t['start']:t['end']],t['literal'])
    def test_om_policy(self):self.assertEqual(self.word('oṃ')['units'],['o','M'])
    def test_markers(self):
        r=self.word("m̐'");self.assertEqual(r['units'],['~',"'"]);self.assertTrue(all(t['kinds']==['MARKER'] for t in r['tokens']))
    def test_excluded_alias(self):self.assertEqual(self.word('ṁ')['status'],'NOT_CONVERTIBLE')
    def test_empty_string(self):self.assertEqual(self.word('')['units'],[])
    def test_missing_table(self):
        with self.assertRaises(ValueError):parse_tables(self.text.replace('pub const IAST:','pub const OTHER:'))
    def test_duplicate_declaration(self):
        with self.assertRaises(ValueError):parse_tables(self.text+'\nconst A: &str = "अ";\n')
    def test_unsupported_row(self):
        with self.assertRaises(ValueError):parse_tables(self.text.replace('(A, "a"),','(A, execute()),',1))
    def test_unsupported_string_escape(self):
        with self.assertRaises(ValueError):string_value('"\\x41"')
    def test_conflicting_map(self):
        p=parse_tables(self.text);p['tables']['SLP1'].append(dict(p['tables']['SLP1'][0],literal='z'))
        with self.assertRaises(ValueError):SoundLexer(p)
    def test_known_vowel_rule(self):self.assertIn('e',self.outputs('a','i'))
    def test_space_and_avagraha(self):self.assertIn("e '",self.outputs('e','a'))
    def test_nasal_marker(self):self.assertIn('~l l',self.outputs('n','l'))
    def test_empty_right_retained(self):self.assertEqual(self.outputs('s',''),['H'])
    def test_comment_does_not_expand_ik(self):self.assertFalse(any(r['function']=='ik_sandhi' and r['first'] in ('x','X') for r in self.rules))
    def test_no_extra_o_loop(self):self.assertFalse(any(r['function']=='ec_sandhi' and r['first']=='o' for r in self.rules))
    def test_odd_n_case_preserved(self):self.assertIn('c C',self.outputs('n','S'));self.assertIn('Y S',self.outputs('n','S'))
    def test_distinct_spacing_derivative(self):
        r=next(r for r in self.rules if r['first']=='e' and r['second']=='a');self.assertEqual(r['result_literal'],"e '");self.assertEqual(r['result_ascii_spaceless'],"e'")
    def test_different_source_layout_rejected(self):
        with self.assertRaises(ValueError):generate_rules('\n'+self.source)

if __name__=='__main__':unittest.main()
