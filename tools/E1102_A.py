"""A: literal source-table extraction and text-line paired gate census."""
import hashlib
import re

PREFIXES = ('l', 'o', 'y', 'ch', 'sh', 'q', 'd', 'x')


def source_table(glyph, group, morph):
    constants = dict(re.findall(r'public static final String (\w+Glyph) = "([a-z]+)";', glyph))
    start = glyph.index('private static String[][][] prefixGlyphsStrings = {')
    end = glyph.index('\n    };', start)
    body = glyph[start:end]
    rows = re.findall(r'\{\{(\w+Glyph)\}, \{([^{}]*)\}\}', body)
    table = {}
    for key, values in rows:
        assert key in constants
        items = re.findall(r'"([a-z]+)"', values)
        assert re.sub(r'"[a-z]+"|,|\s', '', values) == ''
        assert constants[key] not in table
        table[constants[key]] = items
    assert tuple(table) == PREFIXES
    assert table['l'].count('o') == 2 and table['q'] == []
    compact = lambda x: re.sub(r'\s+', '', re.sub(r'/\*.*?\*/|//[^\n]*', '', x, flags=re.S))
    assert 'publicbooleanhasPrefix(Stringprefix){StringfirstToken=tokens.get(0);returnfirstToken.equals(prefix);}' in compact(group)
    assert 'ListprefixesAlreadyTried=newArrayList();for(intj=0;j<7;j++)' in compact(morph)
    anchors = ['rand < 5', 'rand < 34', 'rand < 40', 'rand < 61',
               'rand < 72', 'rand < 88', 'rand < 99']
    section = morph[morph.index('private String choosePrefix('):]
    positions = [section.index(anchor) for anchor in anchors]
    assert positions == sorted(positions)
    assert '!E068Trace.NO_SPECIAL && j == 0 && previousGroup != null && previousGroup.endsWithDyToken() && rand < 90' in section
    assert 'if (startToken.equals(Glyph.oGlyph) || startToken.equals(Glyph.yGlyph))' in morph
    assert 'if (glyphGroup.hasPrefix(glyph))' in morph
    return table


def choose(draw, state, special_enabled):
    assert type(draw) is int and 0 <= draw < 100
    assert type(state) is int and state in (0, 1, 2)
    assert type(special_enabled) is bool
    if special_enabled and state == 2 and draw < 90:
        return 'q'
    if draw < 5: return 'l'
    if draw < 34: return 'o'
    if draw < 40: return 'y'
    if draw < 61: return 'ch'
    if draw < 72: return 'sh'
    if draw < 88: return 'q'
    if draw < 99: return 'd'
    return 'x'


def eligible(prefix, first, table):
    assert type(first) is str and first and first.isascii()
    assert prefix in PREFIXES
    return first in ('o', 'y') if prefix == 'q' else first in table[prefix]


def decimal(value):
    assert re.fullmatch(r'0|[1-9][0-9]*', value)
    return int(value)


def analyze(raw, seed, table, byte_cap=100000000, row_cap=500000):
    assert type(raw) is bytes and raw and len(raw) <= byte_cap
    assert raw.endswith(b'\n') and b'\r' not in raw and b'\0' not in raw
    text = raw.decode('ascii')
    lines = text.splitlines(keepends=True)
    assert 0 < len(lines) <= row_cap
    parsed = [line[:-1].split('\t') for line in lines]
    assert all(len(fields) >= 4 and fields[0] for fields in parsed)
    offset = 0
    seen = set()
    pairs = {key: 0 for key in ('00', '01', '10', '11')}
    hist = {prefix: 0 for prefix in PREFIXES}
    ledger = []
    proposal_count = 0
    for index, fields in enumerate(parsed):
        line_raw = lines[index].encode('ascii')
        if fields[0] == 'P':
            assert len(fields) == 12 and index > 0
            common = [decimal(value) for value in fields[1:4]]
            identifier, trial = map(decimal, fields[4:6])
            state, draw = map(decimal, fields[9:11])
            assert identifier > 0 and identifier not in seen
            seen.add(identifier)
            proposal_count += 1
            assert 0 <= trial < 7 and state in (0, 1, 2) and 0 <= draw < 100
            assert fields[11] in ('true', 'false')
            trigger = trial == 0 and state == 2 and draw < 90
            assert (fields[11] == 'true') == trigger
            before = parsed[index - 1]
            assert before == ['C'] + fields[1:4] + [str(trial), str(state), str(draw)]
            assert fields[6] in PREFIXES and fields[7] and fields[8]
            if trial == 0:
                assert fields[6] == choose(draw, state, True)
            if trigger:
                special = eligible('q', fields[8], table)
                ordinary_prefix = choose(draw, state, False)
                ordinary = eligible(ordinary_prefix, fields[8], table)
                after = parsed[index + 1] if index + 1 < len(parsed) else []
                accepted = bool(after and after[0] == 'Y')
                if accepted:
                    assert len(after) == 6 and after[1:4] == fields[1:4] and after[4] == fields[4]
                assert accepted is special
                cell = str(int(special)) + str(int(ordinary))
                pairs[cell] += 1
                hist[ordinary_prefix] += 1
                ledger.append(dict(seed=seed, proposal_id=identifier, line_ordinal=index + 1,
                    raw_offset=offset, raw_length=len(line_raw), raw_line_SHA256=hashlib.sha256(line_raw).hexdigest(),
                    line=common[0], iteration=common[1], call=common[2], draw=draw,
                    source_group=fields[7], first_token=fields[8], special_prefix='q',
                    ordinary_prefix=ordinary_prefix, special_eligible=special,
                    ordinary_eligible=ordinary, original_immediate_Y=accepted))
        offset += len(line_raw)
    assert offset == len(raw)
    special_count = pairs['10'] + pairs['11']
    ordinary_count = pairs['01'] + pairs['11']
    summary = dict(seed=seed, bytes=len(raw), rows=len(lines), all_P_records=proposal_count,
        trace_SHA256=hashlib.sha256(raw).hexdigest(), selected=len(ledger), paired_cells=pairs,
        ordinary_prefix_counts=hist, special_eligible=special_count,
        ordinary_eligible=ordinary_count, ordinary_minus_special=ordinary_count - special_count,
        discordant=pairs['01'] + pairs['10'], primary=ordinary_count > special_count,
        P1_original_gate_consistent=True, P2_any_discordance=(pairs['01'] + pairs['10'] > 0))
    return dict(summary=summary, ledger=ledger)
