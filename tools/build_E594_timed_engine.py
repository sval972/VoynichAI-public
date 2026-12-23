from pathlib import Path
from datetime import datetime,timezone
import hashlib,json
origin=Path('src/statistics/lazy_inverse_reading_decision.py');source=origin.read_text(encoding='utf8');original_hash=hashlib.sha256(origin.read_bytes()).hexdigest()
def change(old,new):
    global source
    assert source.count(old)==1,old
    source=source.replace(old,new)
change('import math','import math,time')
change('max_states=100000):','max_states=100000,max_seconds=15):\n    started=time.monotonic()\n    if type(max_seconds) not in [int,float] or not math.isfinite(max_seconds) or not 0<max_seconds<=600:\n        raise ValueError("Positive finite wall-clock budget <=600 seconds required")')
change('codeword_domain_size=domain,no_native_or_semantic_claim=True)','codeword_domain_size=domain,no_native_or_semantic_claim=True,\n                    time_limit_seconds=max_seconds,seconds=time.monotonic()-started)')
change('    def tick():\n','    def check_time():\n        nonlocal stop_reason\n        if time.monotonic()-started>=max_seconds:\n            stop_reason="TIME_CAP";raise _Budget()\n\n    def tick():\n        check_time()\n')
change('        while stack:\n','        while stack:\n            check_time()\n')
change('            for word in words:\n','            for word in words:\n                check_time()\n')
target=Path('src/statistics/lazy_inverse_reading_decision_timed.py');assert not target.exists();target.write_text(source,encoding='utf8');tests=Path('tests/test_lazy_inverse_reading_decision.py').read_text(encoding='utf8').replace('lazy_inverse_reading_decision import decide','lazy_inverse_reading_decision_timed import decide')
extra='''
    def test_expired_budget_never_false_negative(self):
        r=run([[0]],['0'],max_seconds=1e-12);self.assertEqual(r['status'],'UNKNOWN_CENSORED');self.assertEqual(r['stop_reason'],'TIME_CAP')
    def test_invalid_wall_budget_refused(self):
        for limit in [0,-1,float('nan'),float('inf'),True,601]:
            with self.assertRaises(ValueError):run([[0]],['0'],max_seconds=limit)
    def test_elapsed_and_limit_retained(self):
        r=run([[0]],['0'],max_seconds=2);self.assertEqual(r['status'],'POSSIBLE');self.assertEqual(r['time_limit_seconds'],2);self.assertGreaterEqual(r['seconds'],0)
'''
tests=tests.replace("if __name__=='__main__':unittest.main()",extra+"\nif __name__=='__main__':unittest.main()");test_path=Path('tests/test_lazy_inverse_reading_decision_timed.py');assert not test_path.exists();test_path.write_text(tests,encoding='utf8');p=Path('research/notes/E594_TIMED_DERIVATIVE_ORIGIN.json');assert not p.exists();p.write_text(json.dumps(dict(created_utc=datetime.now(timezone.utc).isoformat(),origin_path=origin.as_posix(),origin_sha256=original_hash,changes='Wall-clock validation/checks/elapsed receipts only; no key, word, query or branch-order change',seeded_bindings_not_added=True),indent=2),encoding='utf8')
