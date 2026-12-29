from PIL import Image,ImageDraw,ImageFont
from pathlib import Path
img=Image.new('RGBA',(512,512),(6,12,20,0))
d=ImageDraw.Draw(img)
d.rounded_rectangle((2,2,509,509),99,'#092132')
for points,col in [([(128,22),(237,185),(224,185),(128,117),(32,185),(19,185)],'#f4fbff'),([(128,140),(212,208),(128,177),(44,208)],'#38dac6'),([(128,195),(149,213),(128,238),(107,213)],'#f3aa5f')]:
 d.polygon([(x*2,y*2) for x,y in points],fill=col)
img.resize((256,256),Image.Resampling.LANCZOS).save('tools/mark.ico',sizes=[(k,k) for k in [16,24,32,48,64,128,256]])
sp=Image.new("RGBA",(672,205),(6,12,20,0))
icon=img.resize((109,109),Image.Resampling.LANCZOS)
sp.paste(icon,(84,22),icon)
d=ImageDraw.Draw(sp)
f=ImageFont.truetype('project/ui/BarlowCondensed-ExtraBoldItalic.ttf',105)
d.text((208,67),'SKYTRACE',fill='#f0f7fa',font=f,anchor='lm')
d.text((215,124),'C O A S T A L    /    F L I G H T    S I M',font=ImageFont.truetype('project/ui/IBMPlexMono-Medium.ttf',15),fill='#59d1bd',anchor='lm')
d.text((335,176),'해안 지형과 비행 시스템을 불러오는 중',font=ImageFont.truetype('project/ui/NotoKR-Regular.otf',19),fill='#afc4cc',anchor='mm')
sp.save('project/ui/splash.png')
