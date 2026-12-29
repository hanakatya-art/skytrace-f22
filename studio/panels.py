from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import math
f='/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf'
def write(d,xy,txt,size=31,c='#e0e3dd'):
 d.text(xy,txt,fill=c,font=ImageFont.truetype(f,size),anchor='mm',stroke_width=0)
p=Path('studio/maps')
im=Image.new('RGB',(2048,2048),'#12191b');d=ImageDraw.Draw(im)
words=['PWR','FUEL','RPM','LOAD','TRIM','PUSH','OFF','ON','HMD','FLT','FCS','WARN','ARM','SAFE','SEL','DISP','ECM','JETT','RAD','CRS','FWD','AFT','NAV','COM','BRT','DIM','TEST','MODE','CNI','XPDR','ENG','SYS','ALT','DCLT','AUTO','NORM','SET','OPEN','CTRL','LOCK','CANOPY','OXY','LTS','AP','INT','TAC','EMER','HOLD','GEAR','FIRE','LAND','ACL','UP','DOWN','RWR','T/O','AUX','MFD','HDG','ANTI','GEN','MK','A/A','A/G','MENU','RTN','STBY','VHF','UHF','APU','ILS','GND','HUD','JFS','ACK','EXT','CH','VOL','GAIN','WPN']
for i,t in enumerate(words):
 x=i%8*256;y=i//8*112;write(d,(x+128,y+56),t,min(66,347//len(t)+1),'#c4c9c8' if t not in ['WARN','FIRE','EMER'] else '#ffa250')
for i,t in enumerate(['1','2 N','3','4 W','5','6 E','7','8 S','9','CLR','0','ENT']):
 x=i%6*130;y=1140+i//6*130
 d.rounded_rectangle([x+3,y+3,x+126,y+126],12,'#282e32',outline='#434952',width=4)
 write(d,(x+65,y+65),t,49,'#dadfd4')
for k in range(2):
 y=1428+k*126
 d.rectangle((0,y,1312,y+110),fill='#071115')
 write(d,(655,y+54),['UHF   240.50      VHF   128.60      FLT    01','TCN  023X        ILS   110.15       STBY'][k],54,'#8afaca')
for i,t in enumerate(['RESCUE  ◀','DANGER','EJECTION SEAT','NO STEP','CAUTION','USAF  06-112','LIFT HERE','WARNING','OXYGEN','SERVICE','GROUND','EXTERNAL']):
 x=i%4*512;y=1694+i//4*112
 d.rectangle((x,y,x+511,y+111),fill='#adb1b1')
 write(d,(x+256,y+56),t,60 if len(t)<12 else 51,'#353b3d')
im.save(p/'Legends.png')
im=Image.new('RGB',(2048,1024),'#b9c3bf')
d=ImageDraw.Draw(im)
for i,t in enumerate(['AIM-9X      •      021','AIM-120C     •     035','GBU-32      •      010','F-22A     /     AF    06   112','EXTERNAL POWER','UNITED STATES AIR FORCE','JET    INTAKE','RESCUE']):
 y=i*128
 if i==2:d.rectangle([0,y,2047,y+127],fill='#4b5244')
 write(d,(1024,y+62),t,105,'#363a3a' if i!=2 else '#d8c697')
 for j in range(19):
  x=32+j*11;d.rectangle([x,y+18,x+3+(j%3)*2,y+108],fill='#505357')
 if i<3:write(d,(1816,y+62),'SIM  /  '+str(i+1).zfill(2),66,'#666659')
im.save(p/'Stencils.png')
