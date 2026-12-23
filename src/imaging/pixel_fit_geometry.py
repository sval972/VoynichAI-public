"""Declared FIT view preparation and width schedule; unchanged literal labels."""
import numpy as np
from PIL import Image
from src.imaging.line_ctc_control import features

def reading_features(reading):
 if not isinstance(reading,np.ndarray) or reading.dtype!=np.uint8 or reading.ndim!=2 or reading.shape[0]!=32 or not 2<=reading.shape[1]<=1024 or reading.shape[1]%2:raise ValueError('32-high even-width uint8 reading view required')
 physical=reading[:,::-1].copy();X,check=features(physical,np.ones_like(physical,dtype=bool));assert np.array_equal(check,reading)
 return np.ascontiguousarray(X)

def prepare_reading(gray,mask):
 X,view=features(gray,mask);reading=np.array(view,copy=True)
 if reading.shape[1]%2:reading=np.pad(reading,((0,0),(0,1)),constant_values=255)
 reading=np.ascontiguousarray(reading);canonical=reading_features(reading);assert np.array_equal(X,canonical)
 return reading,canonical

def width_schedule(round_number):
 if type(round_number) is not int or round_number<1:raise ValueError('Positive integer round required')
 return 'original' if round_number%2 else ('shrink' if round_number%4==2 else 'expand')

def augmented_frames(T,minimum,kind):
 if type(T) is not int or type(minimum) is not int or not 1<=minimum<=T<=512 or kind not in ('original','shrink','expand'):raise ValueError('Bounded feasible base frames and named geometry required')
 if kind=='original':return T
 return max(minimum,min(512,round(T*(4/5 if kind=='shrink' else 6/5))))

def three_views(reading,minimum):
 X=reading_features(reading);T=len(X);out={'original':dict(reading=reading.copy(),X=X)}
 for kind in ('shrink','expand'):
  target=augmented_frames(T,minimum,kind);r=np.array(Image.fromarray(reading).resize((2*target,32),Image.Resampling.BILINEAR));out[kind]=dict(reading=np.ascontiguousarray(r),X=reading_features(r))
 return out

def pixel_input(reading):
 reading_features(reading)
 return np.ascontiguousarray((1-reading.astype(np.float64)/255)[None,None])
