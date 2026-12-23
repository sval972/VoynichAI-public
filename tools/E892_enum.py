from enum import Enum
def normalize(value):
 t=type(value)
 if not isinstance(value,Enum) or t.__module__!='torchvision.transforms.functional' or t.__name__!='InterpolationMode' or value.name!='BICUBIC' or type(value.value)is not str or value.value!='bicubic':raise ValueError('EXACT_BICUBIC_STRING_ENUM_REQUIRED')
 return dict(module=t.__module__,type=t.__name__,name=value.name,value=value.value)
def scalar_attributes(resize,crop,norm):
 if type(resize.size)is not int or resize.size!=224 or resize.max_size is not None or type(resize.antialias)not in [bool,type(None)] or list(crop.size)!=[224,224] or any(type(n)is not int for n in crop.size) or norm.inplace is not False:raise ValueError('EXACT_SCALAR_TRANSFORM_ATTRIBUTES')
