from fractions import Fraction as F
from tools.E324_four_letter_control_spec import A,GLYPHS,ALPHA,BOUND,SOURCES,KEYS,PHIS,OBS,WORDS
IN_SEEDS=(12001,12002)
NEW_SOURCE={'a':1,'b':1,'c':1,'d':1,'ac':24,'bd':24,'abcd':8,'dcba':8,'aaa':1,'bbb':1,'ccc':1,'ddd':1}
OUTSIDE=(dict(kind='close_channel',word_counts=SOURCES[0],epsilon=F(9,40),seeds=(13001,13002)),dict(kind='strong_channel',word_counts=SOURCES[1],epsilon=F(13,20),seeds=(14001,14002)),dict(kind='new_source',word_counts=NEW_SOURCE,epsilon=F(1,5),seeds=(15001,15002)))
N=512;SIZES=(1,8,64,192,512);THRESHOLD=F(20);CONFIDENCE=F(19,20)
