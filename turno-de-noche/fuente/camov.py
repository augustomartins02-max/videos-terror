import numpy as np
from PIL import Image,ImageDraw,ImageFont
R=np.random.default_rng(1)
for i in range(1,5):
    a=np.asarray(Image.open(f'tex/raw{i}.jpg').resize((640,480)),float);g=a.mean(2,keepdims=True);a=(g*.75+a*.25)*[.85,1.08,.98]*1.25+R.normal(0,9,a.shape);a[::3]*=.8
    im=Image.fromarray(a.clip(0,255).astype('uint8'));d=ImageDraw.Draw(im);f=ImageFont.truetype('fonts/ShareTechMono.ttf',44);d.text((20,14),f'CAM {i}',font=f,fill=(235,255,235));d.text((430,14),'03:00',font=f,fill=(235,255,235));im.save(f'tex/cam{i}.png')
