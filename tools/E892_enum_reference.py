import enum
def normalize(item):
 klass=item.__class__
 if not issubclass(klass,enum.Enum):raise ValueError('ENUM_ONLY')
 fields=(klass.__module__,klass.__name__,item.name,item.value)
 if tuple(type(v) for v in fields)!=(str,str,str,str) or fields!=('torchvision.transforms.functional','InterpolationMode','BICUBIC','bicubic'):raise ValueError('PINNED_ENUM_FIELDS')
 return {'module':fields[0],'type':fields[1],'name':fields[2],'value':fields[3]}
def scalar_attributes(resize,crop,norm):
 expected=resize.size==224 and type(resize.size)is int and resize.max_size is None and (resize.antialias is None or type(resize.antialias)is bool) and tuple(crop.size)==(224,224) and all(type(x)is int for x in crop.size) and norm.inplace is False
 if not expected:raise ValueError('SCALAR_ATTRIBUTES')
