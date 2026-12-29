"""Original synthetic 65.536 x 65.536 km training region. No DEM or map imagery."""
import numpy as np
from scipy.ndimage import gaussian_filter,map_coordinates,maximum_filter
from PIL import Image,ImageDraw
from pathlib import Path
import math,zlib
N=2049;R=Path('project/terrain');rng=np.random.default_rng(77125)
f=np.float32
z,x=np.mgrid[-32768:32769:32,-32768:32769:32].astype(f)
def sat(a):return a.clip(0.,1.)
def step(a,b,x):
 t=sat((x-a)/(b-a))
 return t*t*(3.-2.*t)
def mix(a,b,t):return a+t*(b-a)
def noise(n,vertical=None):
 a=rng.standard_normal((vertical or n,n),dtype=f)
 return np.array(Image.fromarray(a).resize((N,N),Image.Resampling.BICUBIC),dtype=f)
def fb(n,k,l=.53):
 a=np.zeros_like(x)
 for j in range(k):a+=noise(int(n*2**j))*l**j
 return a
def oval(cx,cz,w,h,a=0.):
 u=(x-cx)*math.cos(a)-(z-cz)*math.sin(a)
 v=(z-cz)*math.cos(a)+(x-cx)*math.sin(a)
 return np.hypot(u/w,v/h)
def box(cx,cz,w,h,r):
 v=np.maximum(0,np.abs(x-cx)-w+r)
 u=np.maximum(0,np.abs(z-cz)-h+r)
 return np.hypot(v,u)-r
def valley(h,c,fall=1.):
 return np.exp(-((h/c)**2)*fall)
def texture256(a):return np.uint8(np.clip(a,.0,255.))
def shade(a):return a[...,None]
def color(c):return np.array(c,dtype=f)[None,None,:]
u=fb(12,6);v=fb(9,7)
o=fb(34,6,.5)
# lateral shores, drowned inlets, two high ranges, inland headwaters
xw=x+u*1127+fb(24,4)*264
zw=z+v*1005+fb(32,4)*256
coast=xw+3800+1000*np.sin(zw/2334)-z*.12
north=-zw-12600-x*.08
axis1=xw-10600-3260*np.sin(zw/6351)-zw*.193
axis2=zw+17306-2772*np.sin(xw/8006)+xw*.317
axis3=xw-24890+zw*.177
axis4=zw-19555-3496*np.cos(xw/5525)
# distortion in successive bands produces branching ridgelines
xx=x/32+1024+8.31*fb(32,6)
zz=z/32+1024+8.17*fb(36,6)
ridge=0.;w=1.
for j in range(7):
 n=13*2**j
 raw=rng.standard_normal((n,n),dtype=f)
 r=map_coordinates(raw,[zz*(n-1)/2048,xx*(n-1)/2048],mode='reflect',order=1 if j>4 else 3)
 r=(1.-np.minimum(abs(r)*.68,1.))**1.47
 ridge+=r*w*.602**j
 w=sat(r*1.48+.22)
print('ridged',flush=True)
mass1=valley(axis1,6498)*(.64+.33*valley(z+7062,8110)+.28*valley(z-11363,5187))
mass2=valley(axis2,5771)*(.58+.46*valley(x+3457,10603))
mass3=valley(axis3,5941)*.75
mass4=valley(axis4,5483)*(.46+.35*valley(x-9154,4861))
mass=np.maximum.reduce([mass1,mass2,mass3,mass4])+.13*(mass1+mass2+mass3+mass4)
land=np.maximum.reduce([coast,north,zw-24530+x*.146])
land+=o*270
h=sat(land/2200)*(31+mass*(608+1389*ridge)+202*(.57+ridge*.86)*sat((o+2.26)*.29)+fb(124,5)*16)+np.minimum(land,0.)*.109
# lower coastal plain
h=mix(h,np.minimum(h,48+np.abs(o)*33),.85*step(4115,1541,land))
# islands and cays
for cx,cz,a,b,r,pk in [(-19311,-21047,7186,5288,-.43,1492),(-26130,-11246,4381,2603,-.47,743),(-12766,-10633,3020,1892,.18,628),(-19026,13186,3786,5549,-.41,1108),(-24141,17824,4120,2139,.12,781),(-9368,16571,1591,2583,.02,373),(-14677,20947,5051,3671,.53,1256),(-16257,-2532,3450,2075,-.57,489),(-15849,5542,806,1133,.732,204),(-7703,-8112,1746,2807,-.73,491),(-7086,-4925,694,492,-.4,72),(-9976,11931,1111,835,.11,136),(-5248,8866,1530,1991,.56,371),(-6167,571,574,336,.77,107),(-19856,2744,1569,783,-1.1,238)]:
 e=1.-oval(cx,cz,a,b,r)+.098*o+.076*u
 h=np.maximum(h,pk*sat(e)**.78*(.431+.518*ridge)+np.minimum(0,e)*min(1290,pk*1.6))
# mountain fjord and lake
center=-4672+2024*np.sin(x/6155)+566*np.sin(x/1911)+117*o
val=np.abs(z-center)
h=mix(h,-21+(val-170)*.054,step(1164,149,val)*step(10833,3364,x)*step(-8500,-7219,x))
lake=oval(16137,4584,2873,6062,-.451)+.073*o
h=mix(h,301+(lake-.948)*144,step(2.22,.94,lake))
# Metro region, western breakwater and shipping channel
d=box(-1805,-1627,3219,3730,835)
h=mix(h,18.+1.4*o,step(2160.,.0,d))
city_west=x+5024-.082*(z+1953)-67*np.sin(z/411.)
west_edge=np.minimum((city_west-62)*.297,18.)
h=mix(h,west_edge,step(-3155.,-1895.,city_west)*step(521.,104.,city_west)*step(4690.,1842.,np.abs(z+1600)))
# roll off the southern bank to water and set a river through the city
h=np.minimum(h, -46+ np.maximum(0.,np.abs(z-3410)-571+149*o)*.109 + np.maximum(0.,x+2331)*.17+np.maximum(0.,-x-8550)*.22)
cityriver=-3377+364*np.sin((x+3258)/1612)+.154*(x+2740)
d1=abs(z-cityriver)-202-55*np.cos(x*.0015)
h=np.minimum(h, (d1)*.351+np.maximum(0.,-x-5149)*.73+np.maximum(0.,x-4953)*.64)
# inland estuary flowing down out of the foothills
bed=-1817+592*np.sin(x/1230)+122*o
h=mix(h,19+np.maximum(0.,x-4159)*.051+.155*(abs(z-bed)-155),step(1823.,303.,abs(z-bed))*step(1297,3364,x)*step(11913,7867,x))
# central municipal parks and open waterfront on flat terrain
h=mix(h,16.+.53*u+.74*v,step(41.,139.,x+4856)*step(3582.,1031.,x)*step(2023.,1490.,z)*step(-6681.,-5305.,z)*step(14.,178.,d1))
# port: a low hardstand, protected behind sea walls
d2=box(-4522,-4938,826,514,131)
h=mix(h,12.,step(102.,2.,d2))
h=np.minimum(h,d1*.27+np.maximum(0.,-x-5655)*.57+np.maximum(0.,x+3378)*.81)
# air station, reclaimed tract with a long runway & several aprons
base=box(-7650,6800,699,2290,293)
h=mix(h,np.minimum(14.,10.5-.166*base),step(796.,70.,base))
h=mix(h,14.,step(94,3,base))
# practice island (game geometry only)
d3=oval(-16388,-2284,1390,840,.17)
h=mix(h,37.+.6*u,step(1.43,.84,d3))
# contour finishing; keep the main runway perfectly flush
# Dissect the high cirques into smaller buttresses and fans. Preserve protected flat sites.
detail_a=fb(144,4,.496)
detail_b=fb(38,6,.498)
upper=step(940,2433,h)*step(-1172,3351,x)
h=h+(detail_b*46+detail_a*13+66*ridge-50)*upper
h=h+step(400.,1900.,h)*step(3036.,7126.,x)*(.051*detail_b+.017*detail_a)*(h-221.)
# diffuse the steepest talus faces without flattening the whole ridge
broad=gaussian_filter(h,8.4)
h=mix(h,broad,sat((h-broad-100)*.002)*.468)
h=mix(h,gaussian_filter(h,2.08),step(1407.,2400.,h)*.52)
h=gaussian_filter(np.maximum(h,-325.),.63)
h[base<-83]=14.
h=np.clip(h,-511,6912)
h=np.round(h*8)*.125
print('h',h.min(),h.max(),flush=True)
gz,gx=np.gradient(h,32.)
ny=1./np.sqrt(1.+gx*gx+gz*gz)
nx=-gx*ny;nz=-gz*ny
rug=1.-ny
raw=np.asarray((h+512.)*8,dtype='uint16')
data=np.stack((raw//256,raw%256,texture256((nx*.5+.5)*255+.5),texture256((nz*.5+.5)*255+.5)),axis=-1).astype(np.uint8)
(R/'coast.dat').write_bytes(zlib.compress(data.tobytes(),6))
# Land cover and self-occlusion; local textures add detail at low altitudes.
hi=fb(196,4,.563)
noise1=fb(57,5,.597)
forest=step(-.61,.39,.23*noise1+.44*o+.41*hi)*step(1967.,1483.,h)*step(9.,32.,h)
grass= color([103,114,67])+shade(noise1)*color([11.,8.,5.])
alpine=color([98.,102.,82.])+shade(hi*7)
land=mix(grass,alpine,shade(step(858,1839,h)))
land=mix(land,color([31,62,47])+shade(hi*7),shade(forest))
rocks=sat(step(.142,.558,rug+.076*hi)+step(1593.,2330.,h)*.817)
mtn=color([101.,100.,96.])+shade(8*o+11*hi)+shade(np.sin(h*.038+noise1)*3.)
land=mix(land,mtn,shade(rocks))
snow=step(1681,2190,h-rug*846+o*167+hi*131+nz*376)
land=mix(land,color([220.,229.,237.])+shade(hi*9),shade(snow))
land=mix(color([187.,171.,133.])+shade(hi*9),land,shade(step(1.,13.,h)))
# sunken plots for airport and city
land=mix(land,color([98.,106.,86.])+shade(hi*5),shade(step(131,0,d)*step(6,14,h)))
land=mix(land,color([108.,119.,79.])+shade(hi*5),shade(step(42.,-40.,base)))
ao=(np.maximum(0.,gaussian_filter(h,3)-h)/93+np.maximum(0.,gaussian_filter(h,15)-h)/461)
land=land*shade(np.clip(1.-ao*.716,.46,1.))+shade(hi*3)
# A broad daylight occlusion bake for sheltered ravines.
mask=np.zeros_like(h)
for i in [2,3,4,7,11,14,18,23,31,40,52,68,83,105]:
 delta=np.roll(h,(round(-i*.706),i),axis=(0,1))-h-i*32*1.274
 mask=np.maximum(mask,step(-1,96+i*8,delta))
mask=gaussian_filter(mask,1.)*step(167.,956.,h)
land*=shade(1-.426*mask)
land*=shade(1.-.21*step(6.,1.,h))
Image.fromarray(texture256(land)).resize((2048,2048),Image.Resampling.LANCZOS).save(R/'biomes.jpg',quality=94,subsampling=0)
light=np.clip(ny*.81-nx*.506-nz*.293,0,1)
sea=mix(color([15,45,67]),color([41,136,151]),shade(np.exp(np.minimum(0.,h)*.017)))
chart=mix(sea,land*shade(light*.721+.441),shade(step(0.,2.,h)))
Image.fromarray(texture256(chart)).resize((896,896),Image.Resampling.LANCZOS).save('qa/world.jpg',quality=96)
Image.fromarray(texture256(chart[688:1458,360:1130])).save('qa/island.jpg',quality=96)
water=mix(color([9.,30.,40.]),color([15.,71.,84.]),shade(np.exp(np.minimum(0.,h)*.016)))
chart=mix(water,(color([58.,88.,80.])+shade(step(16,3141,h))*color([66,45,41]))*shade(light*.751+.378),shade(step(.0,1.,h)))
chart+=shade(np.float32(np.abs(h%350)<17.)*(h>328.)*17.)
chart+=shade(np.float32((h>=0.)&(h<12.))*32)
im=Image.fromarray(texture256(chart)).resize((1536,1536),Image.Resampling.LANCZOS)
draw=ImageDraw.Draw(im)
def coord(x,z):return (round(768+x/65536*1536),round(768+z/65536*1536))
for off in range(-4600,1361,385):
 for j,k in [(-5200,-3985),(-2830,1540)]:draw.line([coord(off,j),coord(off,k)],'#698476')
for off in list(range(-5182,-3671,389))+list(range(-2720,1517,386)):
 draw.line([coord(-4623,off),coord(1120,off)],'#698476')
draw.line([coord(-7870,5090),coord(-7870,8510)],'#d6ebe0',3)
im.save(R/'chart.png')
print('done',flush=True)
