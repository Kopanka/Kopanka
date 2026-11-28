"""Visual-only interpolated relief; authored cells remain unchanged."""
import math
from PIL import ImageDraw

def draw_relief(image,cells,ox,oy,dx=64,dy=32,step=13):
    rows,cols=len(cells),len(cells[0])
    def sample(x,y):
        x=max(0,min(cols-1,x)); y=max(0,min(rows-1,y))
        i,j=int(x),int(y); u,v=x-i,y-j
        u=u*u*(3-2*u); v=v*v*(3-2*v)
        z=m=0
        for c,r,w in ((i,j,(1-u)*(1-v)),(min(i+1,cols-1),j,u*(1-v)),(i,min(j+1,rows-1),(1-u)*v),(min(i+1,cols-1),min(j+1,rows-1),u*v)):
            t=cells[r][c]
            z+=w*(0 if t["terrain"]=="sea" else t["elevation"])
            m+=w*(t["terrain"]=="mountain")
        return z,m
    def height(x,y):
        z,m=sample(x,y)
        # Broad non-cell-periodic visual ridges; logical heights unchanged.
        ridge=(0.5+0.5*math.sin(x*.83+y*.49+1.4*math.sin(y*.37)))**2
        return z+2.4*m*m*ridge
    def point(x,y):
        return (ox+(x-y)*dx,oy+(x+y)*dy-height(x,y)*step)
    d=ImageDraw.Draw(image)
    n=12
    for level in range(rows+cols-1):
        for r in range(rows):
            c=level-r
            if not 0<=c<cols or cells[r][c]["terrain"]=="sea": continue
            for k in range(2*n-1):
                for j in range(n):
                    i=k-j
                    if not 0<=i<n: continue
                    x=c-.5+i/n; y=r-.5+j/n; q=1/n
                    xx=x+q/2; yy=y+q/2
                    z,m=sample(xx,yy)
                    slope=height(xx+.12,yy)-height(xx-.12,yy)+height(xx,yy+.12)-height(xx,yy-.12)
                    shade=max(-32,min(32,slope*30))
                    grain=1.5*math.sin(xx*1.7+yy*2.3)+math.sin(xx*4.1-yy*3.3)
                    color=tuple(int(max(0,min(255,a+(b-a)*m+shade+grain))) for a,b in zip((148,178,110),(142,153,128)))
                    d.polygon([point(x,y),point(x+q,y),point(x+q,y+q),point(x,y+q)],fill=color+(255,))
