"""Independent explicit-field assembly; does not call Kraken deserializers."""
import numpy as np
GATES=('inputGate','forgetGate','blockInput','outputGate')
def fields_flat(values,shape):
    a=np.array(list(values),dtype=np.float32)
    if a.size!=int(np.prod(shape)):raise ValueError('Field size mismatch')
    if not np.isfinite(a).all():raise ValueError('Nonfinite weight')
    return a.reshape(shape)
def lstm_fields(params,input_shape,hidden_shape,bias_shape):
    def gates(suffix,shape):
        rows=[list(getattr(params,g+suffix).floatValue) for g in GATES]
        return fields_flat([x for row in rows for x in row],shape)
    return dict(weight_ih=gates('WeightMatrix',input_shape),weight_hh=gates('RecursionMatrix',hidden_shape),bias_hh=gates('BiasVector',bias_shape),bias_ih=np.zeros(bias_shape,dtype=np.float32))
def assert_exact(actual,expected):
    actual=np.asarray(actual)
    if actual.shape!=expected.shape or actual.dtype!=np.float32 or not np.array_equal(actual,expected):raise ValueError('Parameter mismatch')
    return True
