"""Independent stdlib LEF32 row reconstruction; no model imports."""
import struct,math,hashlib
def compare(raw,baseline,order):
 if len(raw)!=16384 or len(baseline)!=16384 or len(order)!=8 or any(type(n)!=int for n in order)or set(order)!=set(range(8)):raise ValueError('shape or order')
 byoriginal={order[slot]:raw[2048*slot:2048*(slot+1)]for slot in range(8)};restored=b''.join(byoriginal[i]for i in range(8));same=[];maximum=0.0
 for i in range(8):
  a=list(struct.iter_unpack('<f',restored[i*2048:(i+1)*2048]));b=list(struct.iter_unpack('<f',baseline[i*2048:(i+1)*2048]));aa=[x[0]for x in a];bb=[x[0]for x in b]
  if any(not math.isfinite(x)for x in aa+bb)or not 0<math.sqrt(math.fsum(x*x for x in aa))<math.inf or not 0<math.sqrt(math.fsum(x*x for x in bb))<math.inf:raise ValueError('invalid vector')
  same.append(restored[i*2048:(i+1)*2048]==baseline[i*2048:(i+1)*2048]);maximum=max(maximum,max(abs(x-y)for x,y in zip(aa,bb)))
 return dict(valid=True,canonical_SHA256=hashlib.sha256(restored).hexdigest(),baseline_SHA256=hashlib.sha256(baseline).hexdigest(),row_bit_identities=same,all_bitwise_identical=all(same),diagnostic_F64_maxabs=maximum,numeric_tolerance_cannot_rescue_bit_mismatch=True)
