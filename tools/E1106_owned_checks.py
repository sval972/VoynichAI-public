"""Source-free positive/negative packet checks; no historical image access."""
from pathlib import Path
import hashlib, json, struct, sys, zlib

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'tools'))
import E1106_review_packet as producer
import E1106_packet_check as checker


def chunk(kind,data):
    return len(data).to_bytes(4,'big')+kind+data+(zlib.crc32(kind+data)&0xffffffff).to_bytes(4,'big')


def run():
    out=ROOT/'results/E1106/v1/owned'
    out.mkdir(parents=True,exist_ok=False)
    # Entirely invented white RGB page, not a source-derived fixture.
    raw=(b'\0'+b'\xff'*(1875*3))*2889
    png=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1875,2889,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(raw))+chunk(b'IEND',b'')
    sha=hashlib.sha256(png).hexdigest()
    page=producer.viewer(png,sha,producer.EXPECTED)
    passed=[]
    def rejects(name,fn):
        try: fn()
        except (ValueError,KeyError): passed.append(name); return
        raise AssertionError('accepted '+name)
    result=checker.check_html(page,sha); passed.append('whole_owned_positive')
    rejects('wrong_source_sha',lambda:producer.png_check(png,'0'*64))
    damaged=bytearray(png); damaged[-1]^=1
    rejects('changed_chunk_crc',lambda:producer.png_check(bytes(damaged),hashlib.sha256(damaged).hexdigest()))
    truncated=png[:-12]
    rejects('missing_iend',lambda:producer.png_check(truncated,hashlib.sha256(truncated).hexdigest()))
    wrong=b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',1874,2889,8,2,0,0,0))+chunk(b'IDAT',b'')+chunk(b'IEND',b'')
    rejects('wrong_dimensions',lambda:producer.png_check(wrong,hashlib.sha256(wrong).hexdigest()))
    rejects('changed_case_order',lambda:producer.viewer(png,sha,list(reversed(producer.EXPECTED))))
    changed=page.replace('width="85" height="90"','width="84" height="90"',1)
    rejects('changed_box',lambda:checker.check_html(changed,sha))
    rejects('missing_case',lambda:checker.check_html(page.replace('id="case_06"','id="missing"'),sha))
    rejects('default_observation',lambda:checker.check_html(page.replace('<option value="yes">','<option value="yes" selected>',1),sha))
    rejects('wrong_category',lambda:checker.check_html(page.replace('value="complete"','value="completely"',1),sha))
    rejects('source_role_leak',lambda:checker.check_html(page.replace('Six-case printed-form review','E813',1),sha))
    rejects('external_tracking',lambda:checker.check_html(page.replace('</head>','<script src="https://example.invalid/x"></script></head>',1),sha))
    rejects('wrong_embedded_identity',lambda:checker.check_html(page,'0'*64))
    rejects('missing_native_scale',lambda:checker.check_html(page.replace('max-width:none','max-width:100%'),sha))
    (out/'owned_review.html').write_text(page,encoding='utf8')
    (out/'viewer_script.js').write_text(result['script'],encoding='utf8')
    (out/'script_test.js').write_text("""'use strict';
const assert = require('assert');
const {formatAnswers} = require('./viewer_script.js');
const blank = formatAnswers({});
assert.strictEqual((blank.match(/^case_0[1-6]$/gm)||[]).length,6);
assert.strictEqual((blank.match(/^identifiable_target: $/gm)||[]).length,6);
assert(!blank.includes('identifiable_target: no'));
assert(formatAnswers({reviewer_code:'A',case_01_identifiable_target:'uncertain',case_02_refused:true}).includes('identifiable_target: uncertain'));
assert(formatAnswers({case_02_refused:true}).includes('case_02\\nrefused: yes'));
assert.throws(()=>formatAnswers({case_01_notes:'x'.repeat(2049)}));
assert(formatAnswers({case_01_notes:'😀'.repeat(2048)}).includes('😀'));
console.log('7 offline answer-export assertions passed');
""",encoding='utf8')
    report={'status':'PASS_SOURCE_FREE','paired_checks':passed,'check_count':len(passed),
            'invented_white_page_sha256':sha,'historical_source_accesses':0,'real_responses':0,
            'limits':'One preparer, shared Python/HTML parser and cryptographic primitives; no browser/device calibration.'}
    with (ROOT/'results/E1106/v1/owned_checks.json').open('x',encoding='utf8') as stream:
        json.dump(report,stream,indent=2);stream.write('\n')
    print(json.dumps({'status':report['status'],'checks':len(passed),'historical_source_accesses':0}))


if __name__=='__main__': run()
