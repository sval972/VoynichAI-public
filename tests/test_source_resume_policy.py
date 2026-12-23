import unittest
from src.corpus.source_resume_policy import may_resume


class ResumePolicyTests(unittest.TestCase):
    def setUp(self):self.run=dict(status='CHECKPOINTED_INCOMPLETE',reason='NETWORK_RANGE_OR_INTEGRITY_EXCEPTION')
    def test_transport(self):
        for t in ['URLError','TimeoutError','SSLError']:self.assertTrue(may_resume(self.run,dict(error=dict(type=t))))
    def test_short_body(self):self.assertTrue(may_resume(self.run,dict(error=dict(type='ValueError',message='CHUNK_LENGTH_REFUSED'))))
    def test_integrity_stop(self):
        for message in ['CHUNK_HASH_REFUSED','RANGE_RESPONSE_REFUSED','FULL_SOURCE_SIZE_OR_MD5_REFUSED','RANGE_LENGTH_HEADER_REFUSED']:self.assertFalse(may_resume(self.run,dict(error=dict(type='ValueError',message=message))))
    def test_other_stop(self):
        for reason in ['EXPLICIT_STOP_MARKER','FOUR_HOUR_PHASE_BOUND','CHECKPOINT_OR_ASSEMBLY_EXCEPTION']:self.assertFalse(may_resume(dict(status='CHECKPOINTED_INCOMPLETE',reason=reason),dict(error=dict(type='TimeoutError'))))
    def test_unrecognized(self):self.assertFalse(may_resume(self.run,dict(error=dict(type='OSError',message='disk'))))
    def test_no_error(self):self.assertFalse(may_resume(self.run,{}))


if __name__=='__main__':unittest.main()
