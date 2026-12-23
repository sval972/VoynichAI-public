"""B: independent manual source scan, byte framing and table-indexed gate census."""
import hashlib

ORDER = ['l', 'o', 'y', 'ch', 'sh', 'q', 'd', 'x']
ORDINARY = ['l'] * 5 + ['o'] * 29 + ['y'] * 6 + ['ch'] * 21 + ['sh'] * 11 + ['q'] * 16 + ['d'] * 11 + ['x']


def source_table(glyph, group, morph):
    constants = {}
    for raw in glyph.split('\n'):
        line = raw.strip()
        if line.startswith('public static final String ') and line.endswith(';'):
            name, value = line[len('public static final String '):-1].split(' = ')
            assert value[0] == value[-1] == '"'
            constants[name] = value[1:-1]
    content = glyph.split('private static String[][][] prefixGlyphsStrings = {')
    assert len(content) == 2
    section = content[1].split('};', 1)[0]
    answer = {}
    for raw in section.split('\n'):
        line = raw.strip()
        if not line: continue
        assert line.startswith('{{') and line.endswith('}},')
        key, values = line[2:-3].split('}, {')
        assert key in constants and constants[key] not in answer
        tokens = []
        if values:
            for item in values.split(', '):
                assert len(item) >= 3 and item[0] == item[-1] == '"'
                tokens.append(item[1:-1])
        answer[constants[key]] = tokens
    assert list(answer) == ORDER and answer['l'][-1] == answer['l'][-5] == 'o' and answer['q'] == []
    method = group.split('public boolean hasPrefix(String prefix) {')
    assert len(method) == 2
    assert method[1].split('}', 1)[0].split() == ['String', 'firstToken', '=', 'tokens.get(0);', 'return', 'firstToken.equals(prefix);']
    ladder = morph.split('private String choosePrefix(')
    assert len(ladder) == 2
    statements = [line.strip() for line in ladder[1].split('\n    /**', 1)[0].split('\n')]
    wanted = [(5, 'lGlyph'), (34, 'oGlyph'), (40, 'yGlyph'), (61, 'chGlyph'),
              (72, 'shGlyph'), (88, 'qGlyph'), (99, 'dGlyph')]
    for limit, name in wanted:
        matching = [i for i, line in enumerate(statements) if 'rand < ' + str(limit) in line]
        assert len(matching) == 1 and statements[matching[0] + 1] == 'return Glyph.' + name + ';'
    assert 'for (int j = 0; j < 7; j++) {' in morph
    assert 'List prefixesAlreadyTried = new ArrayList();' in morph
    assert 'startToken.equals(Glyph.oGlyph) || startToken.equals(Glyph.yGlyph)' in morph
    assert '&& previousGroup.endsWithDyToken() && rand < 90)' in morph
    return answer


def choose(draw, state, special_enabled):
    assert type(draw) == int and draw in range(100)
    assert type(state) == int and state in range(3) and type(special_enabled) == bool
    return 'q' if (special_enabled, state, draw < 90) == (True, 2, True) else ORDINARY[draw]


def eligible(prefix, first, table):
    assert prefix in ORDER and type(first) == str and first and all(ord(c) < 128 for c in first)
    accepted = set(table[prefix]) if prefix != 'q' else {'o', 'y'}
    return first in accepted


def number(value):
    assert value and (len(value) == 1 or value[0] != 48)
    result = 0
    for item in value:
        assert 48 <= item <= 57
        result = result * 10 + item - 48
    return result


def analyze(raw, seed, table, byte_cap=100000000, row_cap=500000):
    assert type(raw) == bytes and 0 < len(raw) <= byte_cap and raw[-1] == 10
    records = []
    start = 0
    for pos, value in enumerate(raw):
        assert value < 128 and value not in (0, 13)
        if value == 10:
            fields = []
            cursor = start
            for j in range(start, pos):
                if raw[j] == 9:
                    fields.append(raw[cursor:j]); cursor = j + 1
            fields.append(raw[cursor:pos])
            assert len(fields) >= 4 and fields[0]
            records.append((start, pos + 1, fields)); start = pos + 1
    assert start == len(raw) and 0 < len(records) <= row_cap
    ids = set()
    ledger = []
    proposal_total = 0
    for ordinal in range(len(records)):
        begin, end, parts = records[ordinal]
        if parts[0] != b'P': continue
        proposal_total += 1
        assert len(parts) == 12 and ordinal > 0
        context = [number(item) for item in parts[1:4]]
        ident, trial = number(parts[4]), number(parts[5])
        state, draw = number(parts[9]), number(parts[10])
        assert ident > 0 and ident not in ids; ids.add(ident)
        assert trial in range(7) and state in range(3) and draw in range(100)
        assert parts[11] in (b'true', b'false')
        trigger = (trial, state, draw < 90) == (0, 2, True)
        assert (parts[11] == b'true') == trigger
        previous = records[ordinal - 1][2]
        assert previous == [b'C'] + parts[1:4] + [parts[5], parts[9], parts[10]]
        prefix = parts[6].decode('ascii')
        assert prefix in ORDER and parts[7] and parts[8]
        if trial == 0: assert prefix == choose(draw, state, True)
        if not trigger: continue
        first = parts[8].decode('ascii')
        alternative = ORDINARY[draw]
        yes_special = first in {'o', 'y'}
        yes_ordinary = eligible(alternative, first, table)
        following = records[ordinal + 1][2] if ordinal + 1 < len(records) else []
        accepted = bool(following and following[0] == b'Y')
        if accepted:
            assert len(following) == 6 and following[1:5] == parts[1:5]
        assert accepted == yes_special
        ledger.append(dict(seed=seed, proposal_id=ident, line_ordinal=ordinal + 1,
            raw_offset=begin, raw_length=end - begin, raw_line_SHA256=hashlib.sha256(raw[begin:end]).hexdigest(),
            line=context[0], iteration=context[1], call=context[2], draw=draw,
            source_group=parts[7].decode('ascii'), first_token=first, special_prefix='q',
            ordinary_prefix=alternative, special_eligible=yes_special,
            ordinary_eligible=yes_ordinary, original_immediate_Y=accepted))
    cells = {key: 0 for key in ('00', '01', '10', '11')}
    histogram = {key: 0 for key in ORDER}
    for item in ledger:
        key = ('1' if item['special_eligible'] else '0') + ('1' if item['ordinary_eligible'] else '0')
        cells[key] += 1; histogram[item['ordinary_prefix']] += 1
    s = sum(1 for item in ledger if item['special_eligible'])
    o = sum(1 for item in ledger if item['ordinary_eligible'])
    discord = sum(1 for item in ledger if item['special_eligible'] != item['ordinary_eligible'])
    summary = dict(seed=seed, bytes=len(raw), rows=len(records), all_P_records=proposal_total,
        trace_SHA256=hashlib.sha256(raw).hexdigest(), selected=len(ledger), paired_cells=cells,
        ordinary_prefix_counts=histogram, special_eligible=s, ordinary_eligible=o,
        ordinary_minus_special=o-s, discordant=discord, primary=o>s,
        P1_original_gate_consistent=True, P2_any_discordance=discord>0)
    return dict(summary=summary, ledger=ledger)
