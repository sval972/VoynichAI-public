from tools.E1009_frame_A import load
from tools.E1009_certificate_A import certify
from tools.E1009_selector_A import select as old_select
from tools.E1010_selection_A import load as old_load
from tools.E1015_selector_A import select
def project(problem):
 import zlib
 from tools.E896_common import local
 source=local(problem['input']['path']);assert source.stat().st_size<=16*2**20;decoder=zlib.decompressobj(31);raw=decoder.decompress(source.read_bytes(),16*2**20+1);assert decoder.eof and not decoder.unconsumed_tail and not decoder.unused_data and len(raw)<=16*2**20
 pairs=certify(load(problem['input'],problem['profile']),problem['profile']);pilot=old_load(problem['pilot'],problem['pilot_logical_SHA256']);old,original=old_select(pairs)
 if old['prediction_pass'] is not True or original!=pilot:raise ValueError('exact original pilot source membership')
 return select(pairs,pilot,problem['groups'],problem['group_size'])
