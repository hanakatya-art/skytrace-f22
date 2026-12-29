# A group of recognisable harbour landmarks, theatres and high-rises.
group('Marina • Arts district',24600)
state=rng.getstate();rng.seed(4482)
def plot(i,j):
 x=-4416+208*i;z=-5156+208*j
 box((x,16,z),(182,5.7,182),'80898a',8)
 return x,z
def flare(x,z,y,spin):
 tube((x, y+1,z),10.81,1.8,'78888c',10)
 disc((x,y+2,z),8.7,'585f62')
 for xr in [-2.8,2.8]:
  box((x+xr,y+2.1,z),(.84,.14,9.6),'efe7db')
 box((x,y+2.1,z),(6.4,.14,1.),'efe7db')
 for j in range(6):sig(x+9*cos(tau*j/6),y+2.2,z+9*sin(tau*j/6),'66e37f',1.762)
def pavilion(x,z):
 box((x,21.23,z),(165,7,161),'9a9791')
 box((x,35,z),(107,26,124),'476972',11,0.,18.16)
 for side in [-1,1]:
  for a in range(2):
   anchor=z-31+62*a
   def pt(t,u):
    bow=sin(t*pi)**.68
    h=(51.-a*11)*(1.-.29*u*u)*bow
    return (x+side*(2+t*75.),35+14.*(1.-u*u)+h+(.5-t)*18.,anchor+u*(20+19*t))
   for k in range(16):
    t=k/16.
    for j in range(-6,6):
     u=j/6.
     p0=pt(t,u);p1=pt(t+1/16,u);p2=pt(t+1/16,u+1/6);p3=pt(t,u+1/6)
     quad(p0,p1,p2,p3, 'ece8db' if j%2 else 'cbd2d3')
     if not j%3:plank(p0,p1,1.1,1.5,'f1ecdb',3)
     if abs(j)==6:plank(p0,(p0[0],23.,p0[2]),1.,1.,'bac2c0')
   for ks in [-1,1]:
    for k in range(16):
     p,q=pt(k/16,ks),pt((k+1)/16,ks)
     quad((p[0],23.,p[2]),p,q,(q[0],23.,q[2]),'376173',2)
 for x0 in [x-79,x+79]:
  for j in range(-4,5):
   sig(x0,23,z+19*j,'bdfff8',2.31)
 blocker(x,z,145.,131.,93);contact(x,z,145,121,85)
pavilion(*plot(0,15))
# interlinked inclined pair
def gate(x,z,y,cap,b,basecol):
 w0=40.5
 for k in [-1,1]:
  ang=k*.0634
  xx=x+k*49
  box((xx,y+.5*b,z),(w0,b,62),basecol,11,.0,18.98+k*.18,ang)
  for v in [-1,1]:
   box((xx,y+.5*b,z+30*v),(w0+3,b+1,3),'677881',11,.0,7.64,ang)
   for g in [-1,1]:
    box((xx+g*(w0/2),y+.5*b,z+31.7*v),(2.4,b+.7,2.9),'c0c3b9',0,0,0,ang)
  for j in range(1,6):
   yy=b*j/6.
   box((xx+ang*(b*.5-yy),y+yy,z),(w0+1.26,1.91,65),'8da3a7',2 if j in [2,4] else 0)
  sig(xx-k*9.41,y+b+7,z,'ff5637',2.98,3)
  blocker(xx,z,49.,63.,y+b);contact(xx,z,51,62,y+b)
 box((x,y+b*.715,z),(71,17.2,44),'739097',11,0,33.)
 box((x,y+b*.721+8.7,z),(75,2.23,44),'d6d8d5')
 box((x,y+b+1.5,z),(139,15.7,77),'657e85',11,0,36.)
 box((x,y+b+9.56,z),(141,1.9,79),'bacacf')
 box((x,y+b+10.91,z),(111,1.44,54),'426544')
 for k in [-1,1]:box((x,y+b+12.1,z+28*k),(135,1.51,2.),"dbe4df",3)
 blocker(x,z,118.,59.,y+b+13)
 flare(x+34,z,y+b+12.,0.)
 for j in range(5):box((x-61+11*j,y+b+12.4,z),(6.8,1.5,23.),'283f59')
for i,j,b,col in [(1,16,229.,'39697b'),(9,17,317.,'346374'),(13,24,183.,'b9c0b9')]:
 x,z=plot(i,j)
 box((x,27,z),(147,16,109),'a9adad',10,0,27.)
 gate(x,z,35.,0,b,col)
# Glazed sculpted cores, a continuous crown and a lit communication mast.
def spiral(x,z,h,scale,color,steps=11,flip=1):
 base=18.65
 for j in range(steps):
  a=flip*j*.061
  w=scale*(1.09-.329*j/steps)
  y=base+(j+.5)*h/steps
  box((x,y,z),(w,h/steps+.396,w),color,11,a,71.4)
  box((x,y+h/steps*.5,z),(w+3,1.81,w+3),'b2c0c1',2 if j in [2,8,steps-1] else 0,a)
  for u,v in [(-1,-1),(-1,1),(1,-1),(1,1)]:
   p=rotate((w*.49*u,y,w*.49*v),x,z,a)
   box(p,(3.42,h/steps,3.42),'b2c0c1',0,a)
 top=base+h
 tube((x,top+6,z),w*.437,12.,'637882',12,w*.216)
 rod((x,top+12,z),(x,top+h*.153,z),2.43,'b7c0c3',8,.68)
 sig(x,top+h*.153,z,'ff5143',3.65,3)
 blocker(x,z,scale,scale,top);contact(x,z,scale,scale,h)
for i,j,hgt,col in [(5,13,336,'305667'),(7,14,385,'3b6373'),(5,20,261,'377175'),(3,25,176,'587c8c'),(1,29,146,'b8bdb8'),(13,13,287,'997461')]:
 x,z=plot(i,j)
 spiral(x-17,z,hgt,76.,col,9,-1 if j%2 else 1)
 for side in [-1,1]:tower(x+57,z+side*37,39,55,hgt*.29,11)
# Apartments with roof gardens, glazed terraces and pool decks
for i,j in [(0,27),(0,28),(1,23),(0,12),(5,28),(10,22)]:
 x,z=plot(i,j)
 box((x,32,z),(144,26,127),'b9b8ab',12,.0,3.64)
 for k in [-1,1]:
  x0=x+17
  hgt=rf(59,119)
  box((x0,45+hgt*.5,z+33*k),(63,hgt,38),'5d7885',11,.0,44.)
  for q in range(9):
   box((x0,45+hgt*q/8,z+33*k),(67,1.991,41),'cccabe')
  blocker(x0,z+33*k,61,39,hgt+46)
  contact(x0,z+33*k,61,39,hgt+46)
 box((x-46,45.548,z),(23,1.,93),'d9d3c6')
 box((x-46,46.11,z),(17,.16,82),'277c93')
 for k in range(9):
  box((x-28,46.,z-41+k*10),(6.,1.6,3.26),'bac1b9')
 blocker(x,z,142,128,45)
# A marina walk and slips for small craft.
for x,z in [(-4763,526),(-4862,-1177),(-4891,-1836)]:
 pier_y=8.1
 box((x,pier_y*.5,z),(49,pier_y+7.35,314),'84827a')
 for j in range(7):
  zq=z-132+j*45
  box((x-95,3.78,zq),(176,9.86,9.85),'868986')
  for side in [-1,1]:
   for k in range(9):
    xp=x-34-16.4*k
    z0=zq+side*11.
    if rand()>.783 or alt(xp,z0)>1.:continue
    box((xp,1.72,z0),(6.74,3.3,11.42),'efeddf')
    box((xp,4.,z0+2),(4.82,2.1,5.7),'567583')
    if k%3==0:rod((xp,4.7,z0),(xp,21,z0),.14,'ecedeb',4)
  sig(x-181,12.,zq,'ffb35a',2.4)
rng.setstate(state)
