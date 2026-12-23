"""Locate a new, controlled q-to-interior spacing panel in TRAIN only."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import json
import re
import subprocess
import sys
import time

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from tools import E1488 as canvases, E1566 as lifecycle

base, archive, encode = canvases.base, canvases.archive, canvases.encode
OUT = 'results/E1576/selection'
REG = 'data/metadata/E1576_selection_registration.json'
PROTOCOL = 'experiments/E1576_Q_ATTACHMENT_SELECTION_PROTOCOL.md'
EXCLUSIONS = 'data/metadata/E1573_registration.json'
SOURCES = canvases.sources()


def select(frames, inventory, split, folds, excluded, audit):
    mapped = canvases.mapping(inventory, audit)
    indexed = {}
    for witness in base.VIEWS:
        rows = frames[witness]
        base.validate_frame(rows, split, folds, base.ALPHABET)
        indexed[witness] = {row['locus']: row for row in rows}
        assert len(indexed[witness]) == len(rows)
    zl, it = base.VIEWS
    if audit:
        records = sorted((locus, witness) for witness, table in indexed.items() for locus in table)
        common = [locus for locus, entries in groupby(records, key=lambda pair: pair[0]) if len(list(entries)) == 2]
    else:
        common = sorted(set(indexed[zl]) & set(indexed[it]))

    dispositions, pages = [], defaultdict(list)
    for locus in common:
        a, b = indexed[zl][locus], indexed[it][locus]
        assert all(a[k] == b[k] for k in ('locus', 'page', 'group', 'fold'))
        page, group = a['page'], a['group']
        words = a['line'].split(' ')
        reason = 'ELIGIBLE_LINE'
        if group in excluded:
            reason = 'EXCLUDED_CLOSED_OR_PRIMED_GROUP'
        elif page not in mapped or not re.fullmatch(r'f\d+[rv]', page) or not re.fullmatch(re.escape(page)+r'\.\d+', locus):
            reason = 'NO_ORDINARY_UNIQUE_CANVAS_LOCUS'
        elif a['line'] != b['line']:
            reason = 'COMPLETE_LINE_DISAGREEMENT'
        elif not 5 <= len(words) <= 16:
            reason = 'LINE_OUTSIDE_LOCALIZATION_COUNT_RANGE'
        identity = dict(locus=locus, page=page, group=group, fold=a['fold'],
                        source_indices={zl: a['source_index'], it: b['source_index']},
                        source_line_digests={zl: sha256(encode(a['line'])).hexdigest(),
                                             it: sha256(encode(b['line'])).hexdigest()})
        dispositions.append(identity | dict(reason=reason))
        if reason == 'ELIGIBLE_LINE':
            pages[page].append(identity | dict(words=words))

    candidates, page_support = [], []
    for page, rows in sorted(pages.items(), key=lambda item: (int(item[0][1:-1]), item[0][-1])):
        by_word = defaultdict(list)
        for row in sorted(rows, key=lambda value: int(value['locus'].split('.')[-1])):
            for i in range(2, len(row['words'])-1):
                word = row['words'][i]
                by_word[word].append(dict(row=row, word_index=i))
        qualifying = []
        for word in sorted(by_word):
            if not re.match(r'^qo[ktadlr]', word):
                continue
            q_rows = list({r['row']['locus']: r for r in reversed(by_word[word])}.values())
            q_rows.sort(key=lambda r: (int(r['row']['locus'].split('.')[-1]), r['word_index']))
            if len(q_rows) < 2:
                continue
            targets = q_rows[:2]
            seen = {r['row']['locus'] for r in targets}
            plain = [r for r in by_word[word[1:]] if r['row']['locus'] not in seen]
            if plain:
                qualifying.append(dict(word=word, targets=targets, plain_control=plain[0]))
        page_support.append(dict(page=page, eligible_lines=len(rows), qualifying_families=len(qualifying)))
        if qualifying:
            best = min(qualifying, key=lambda r: (int(r['targets'][0]['row']['locus'].split('.')[-1]),
                                                  r['targets'][0]['word_index'], r['word']))
            candidates.append(dict(page=page, canvas=mapped[page], **best))
    return dict(outcome='READY_FOR_HISTORY_ONLY' if candidates else 'UNASSESSABLE_SUPPORT',
                common_loci=len(common), dispositions=dispositions, reasons=dict(Counter(r['reason'] for r in dispositions)),
                unmatched={w: sorted(set(table)-set(common)) for w, table in indexed.items()},
                original_lines={w: len(table) for w, table in indexed.items()},
                page_support=page_support, candidates=candidates[:3], qualifying_pages=len(candidates), image_access=0)


def owned():
    page, group = 'f8r', 'f8'
    lines = ('o al qol oky aiin', 'o al qol chy aiin', 'o aiin ol oky dai')
    frames = {v: [dict(source_index=i, page=page, locus=page+'.'+str(i+1), group=group,
                       fold=0, line=line, K=len(line.split()), glyphs=len(line.replace(' ', '')))
                  for i, line in enumerate(lines)] for v in base.VIEWS}
    inventory = {'canvases': [dict(label={'en': ['8r']}, images=[{'id': 'https://owned.invalid/source.jpg',
                                                                'format': 'image/jpeg'}],
                                   canvas_id='owned', width=250, height=450)]}
    split, folds = {group: {'split': 'train', 'pages': [page]}}, {group: 0}
    a = select(frames, inventory, split, folds, set(), False)
    b = select(frames, inventory, split, folds, set(), True)
    assert a == b and a['candidates'][0]['word'] == 'qol'
    assert not select(frames, inventory, split, folds, {group}, True)['candidates']
    missing = {v: rows[:2] for v, rows in frames.items()}
    assert not select(missing, inventory, split, folds, set(), False)['candidates']
    return dict(status='PASS', source_payload_reads=0, exact_join_and_three_distinct_lines=True,
                missing_control_and_closed_group_refused=True)


def main():
    if sys.argv[1:] == ['--owned']:
        print(json.dumps(owned()))
        return
    audit = '--audit' in sys.argv
    phase = 'auditor' if audit else 'producer'
    freeze = sys.argv[sys.argv.index('--freeze-commit')+1]
    reg = base.load(REG)
    assert reg['sources'] == SOURCES and all(base.sha(p) == h for p, h in reg['bindings'].items())
    assert subprocess.check_output(['git', 'rev-parse', 'HEAD'], cwd=ROOT, text=True).strip() == freeze
    for path in (REG, PROTOCOL, 'tools/q_attachment_select.py'):
        assert sha256(subprocess.check_output(['git', 'show', f'{freeze}:{path}'], cwd=ROOT)).hexdigest() == base.sha(path)
    allowed = SOURCES[phase]
    base.write(f'{OUT}/{phase}_started.json', dict(freeze_commit=freeze, sources=allowed, image_access=0))
    start, consumed = time.monotonic(), []
    try:
        contents = {}
        with (ROOT/OUT/f'{phase}_source_journal.jsonl').open('x', encoding='utf8') as journal:
            for path, checksum in allowed.items():
                consumed.append(path)
                journal.write(json.dumps(dict(path=path, sha256=checksum))+'\n')
                journal.flush()
                if path.endswith('.gz'):
                    raw = archive.read_once(path, checksum, cap=8*1024**2)
                else:
                    raw = (ROOT/path).read_bytes()
                    assert len(raw) < 4*1024**2 and sha256(raw).hexdigest() == checksum
                contents[path] = json.loads(raw)
        frames = {v: contents[f'results/E1165/v1/{v}/frame.json.gz'] for v in base.VIEWS}
        assert [len(frames[v]) for v in base.VIEWS] == [682, 1575]
        folds = base.load('data/metadata/E005_development_folds.json')['folds']
        split = base.load('data/metadata/folio_split.json')
        result = select(frames, contents[canvases.MAP], split, folds, set(reg['excluded_groups']), audit)
        assert time.monotonic()-start < 60
        print(json.dumps(lifecycle.finalize(result, audit, freeze, OUT, consumed, time.monotonic()-start, 0)))
    except BaseException as error:
        base.write(f'{OUT}/{phase}_original_failure.json', dict(error_type=type(error).__name__, error=str(error),
                                                              consumed=consumed, no_source_retry=True))
        raise


if __name__ == '__main__':
    main()
