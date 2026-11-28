"""Deterministic preview-only landscape finishing."""
from PIL import Image, ImageChops, ImageFilter
import random, math

def finish_surface(image,sea):
    rng=random.Random(1205)
    rgb=image.convert("RGB")
    def noise(w,h):
        n=Image.new("L",(w,h))
        n.putdata([rng.randrange(256) for _ in range(w*h)])
        return n.resize(image.size,Image.Resampling.BICUBIC)
    n=ImageChops.blend(noise(95,53),noise(550,310),.35)
    delta=n.point(lambda v: int(v*.10)+114)
    bands=[ImageChops.add(b,delta,offset=-127) for b in rgb.split()]
    textured=Image.merge("RGB",bands).convert("RGBA")
    # Do not texture the neutral outside-map background.
    diff=ImageChops.difference(rgb,Image.new("RGB",image.size,(220,230,219)))
    r,g,b=diff.split()
    mask=ImageChops.lighter(ImageChops.lighter(r,g),b).point(lambda v:255 if v else 0)
    image.paste(textured,(0,0),mask)

def rocky_crest(d,x,y,h,rng):
    for i in range(7):
        t=rng.uniform(.25,.8)
        yy=y-h*t
        xx=x+rng.uniform(-9,9)*(1-t)
        d.line([(xx,yy),(xx-10*(1-t),yy+8),(xx-15*(1-t),yy+12)],fill=(172,176,155,255),width=1)
        d.line([(xx+3,yy),(xx+12*(1-t),yy+10)],fill=(100,114,104,255),width=1)

def river_detail(d,curve):
    for i in range(12,len(curve)-12,19):
        x,y=curve[i]
        a,b=curve[i-2],curve[i+2]
        vx,vy=b[0]-a[0],b[1]-a[1]
        length=math.hypot(vx,vy) or 1
        d.line([(x-vx/length*3,y-vy/length*3),(x+vx/length*3,y+vy/length*3)],fill=(78,153,177,255),width=1)
