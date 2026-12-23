CASES=[('white',1,1,'white'),('black',17,17,'black'),('colour',31,13,'colour'),('ramp_portrait',9,17,'ramp'),('ramp_landscape',17,9,'ramp'),('odd_square',15,15,'ramp'),('frame_geometry',732,1254,'ramp')]
def pixel(x,y,kind):
 if kind=='white':return (255,255,255)
 if kind=='black':return (0,0,0)
 if kind=='colour':return (12,128,240)
 assert kind=='ramp';return ((17*x+3*y)%256,(7*x+11*y)%256,(x+19*y)%256)
