from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
root=Path('project/terrain')
im=Image.new('RGBA',(2048,2048),(0,0,0,0))
for j,s in enumerate(['36','18','H','→','A  36','B  18','C  36','H  03','06','07','08','09','RAMP','TAXI','36 – 18','18 – 36']):
 card=Image.new('RGBA',(512,512),(0,0,0,0))
 d=ImageDraw.Draw(card)
 if j<4:
  col='#f8f6e9';d.rectangle([0,0,511,511],fill='#45494c')
  a=Image.new('L',(1170,660),0);dd=ImageDraw.Draw(a)
  f=ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSansCondensed-Bold.ttf',706)
  dd.text((585,310),s,font=f,anchor='mm',fill=255)
  a=a.crop(a.getbbox()).resize((474 if j<2 else 397,469),Image.Resampling.LANCZOS)
  if j==2:d.ellipse([4,4,507,507],outline=col,width=19)
  card.paste(col,((512-a.width)//2,17,(512-a.width)//2+a.width,17+a.height),a)
 else:
  d.rectangle((0,0,511,511),fill='#b98934' if j<8 or j in [12,13] else ('#963633' if j>=14 else '#283e48'))
  a=Image.new('L',(1294,660),0);dd=ImageDraw.Draw(a)
  f=ImageFont.truetype('project/ui/BarlowCondensed-SemiBold.ttf',389)
  dd.text((647,304),s,font=f,anchor='mm',fill=255)
  a=a.crop(a.getbbox()).resize((408,332),Image.Resampling.LANCZOS)
  card.paste('#241f23' if j in [4,5,6,7,12,13] else '#f5f0df',(52,90,460,422),a)
  d.rectangle((14,14,497,497),outline='#e0decf',width=7)
 im.paste(card,(j%4*512,j//4*512))
im.convert('RGB').save(root/'apron.png')
