import io
import json
import unittest

from tools import E1247 as study


def occurrence(source, group, position, word):
    page = group+'r'
    q = word.startswith('q')
    return dict(source_index=source, locus=f'{page}.{source}', index=position, page=page, group=group,
                base=list(word[1:] if q else word), role='FIXTURE_UNUSED', q=q, y=None,
                excluded=word == 'q', analysis_role='validation')


def encode(rows):
    return b''.join((json.dumps(r, separators=(',', ':'))+'\n').encode() for r in rows)


def fixture():
    groups = [f'f{i}' for i in range(20,26)]
    rows = []
    for i, group in enumerate(groups):
        for j in range(8):
            words = ('a', 'ay', 'qok', 'k') if j % 2 else ('ay', 'a', 'ok', 'k')
            rows.extend(occurrence(i*8+j, group, k, w) for k, w in enumerate(words, 1))
    grant = dict(groups=groups, pages=[g+'r' for g in groups])
    split = {g: dict(split='validation', pages=[g+'r']) for g in groups}
    return grant, split, {view: encode(rows) for view in study.base.VIEWS}


class QLagTransportTests(unittest.TestCase):
    def test_scope_refuses_invalid_body_before_spelling_parse(self):
        grant, split, _ = fixture()
        payload = encode([occurrence(1,'f57',1,'qok')]).split(b'"base":')[0]+b'"base":NOT_JSON'
        for audit in (False, True):
            with self.assertRaises((AssertionError, ValueError)) as caught:
                study.prepare(io.BytesIO(payload), grant, split, audit)
            self.assertNotIsInstance(caught.exception, json.JSONDecodeError)

    def test_known_tail_agrees_with_full_training_projection_at_scored_positions(self):
        grant, split, sources = fixture()
        for audit in (False, True):
            transported = study.prepare(io.BytesIO(sources['ZL_EVA']), grant, split, audit)
            frame = []
            for source in range(48):
                g = grant['groups'][source//8]
                tail = 'a ay qok k' if source % 2 else 'ay a ok k'
                frame.append(dict(source_index=source, locus=f'{g}r.{source}', page=g+'r',
                                  group=g, fold=0, line='y '+tail))
            full = study.lag.prepare(frame, audit)
            self.assertEqual(transported['strata'], json.loads(json.dumps(full['strata'])))
            self.assertEqual(transported['support'], full['support'])

    def test_missing_index_refused_by_both_parsers(self):
        grant, split, _ = fixture()
        payload = encode([occurrence(2, 'f20', 1, 'a'), occurrence(2, 'f20', 3, 'ok')])
        for audit in (False, True):
            with self.assertRaises((AssertionError, ValueError)):
                study.prepare(io.BytesIO(payload), grant, split, audit)
