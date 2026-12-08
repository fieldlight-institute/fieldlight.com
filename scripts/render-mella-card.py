#!/usr/bin/env python3
"""Render Mella's 1200 x 630 editorial share image; Pillow + macOS Georgia/Arial.
The committed PNG is the release artifact; deployment needs no rendering tools.
"""
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'assets/mella-share-v1.png'
S = 3
W, H = 1200, 630
FONTS = Path('/System/Library/Fonts/Supplemental')
CREAM, MINT, COPPER = '#f4f0e5', '#c0d2c2', '#e4b995'
base = Image.new('RGB', (W, H))
pixels = base.load()
for y in range(H):
    for x in range(W):
        glow = math.exp(-(((x-1000)/410)**2 + ((y-320)/340)**2))
        pixels[x,y] = (int(17+4*glow), int(45+12*glow), int(52+9*glow))
im = base.resize((W*S,H*S), Image.Resampling.BICUBIC)
d = ImageDraw.Draw(im)
def line(points, color, width=1):
    d.line([(round(x*S),round(y*S)) for x,y in points],fill=color,width=round(width*S))
def text(x,y,value,size,color=CREAM,font='Arial.ttf',limit=1130):
    f=ImageFont.truetype(str(FONTS/font),round(size*S))
    assert x+d.textlength(value,font=f)/S <= limit, value
    d.text((x*S,y*S),value,font=f,fill=color,anchor='lt')
def spaced(x,y,value,size=16,color=MINT,space=2.5):
    f=ImageFont.truetype(str(FONTS/'Arial.ttf'),size*S)
    for c in value:
        d.text((x*S,y*S),c,font=f,fill=color,anchor='lt')
        x += d.textlength(c,font=f)/S + space

def circle(cx,cy,r,color,width=1,fill=None):
    d.ellipse(((cx-r)*S,(cy-r)*S,(cx+r)*S,(cy+r)*S),outline=color,width=round(width*S),fill=fill)

# A continuous thread passes through distinct places, echoing the page's network.
cx,cy=975,302
for radius in (62,105,148): circle(cx,cy,radius,'#36555b')
points=[]
for n in range(301):
    t=n/300
    # An open, gently turning path through the circular field.
    x=(1-t)**3*835+3*(1-t)**2*t*1110+3*(1-t)*t*t*830+t**3*1100
    y=(1-t)**3*200+3*(1-t)**2*t*115+3*(1-t)*t*t*485+t**3*398
    points.append((x,y))
line(points,COPPER,2)
for x,y,r in [(835,200,7),(975,302,11),(1100,398,7)]:
    circle(x,y,r+6,'#5a7778',1,fill='#15363d')
    circle(x,y,r,CREAM,1,fill=CREAM)

spaced(72,67,'FIELDLIGHT',18,COPPER,3.1)
text(66,176,'Meet Mella.',108,font='Georgia.ttf',limit=790)
text(72,333,'Come with a question.',32,MINT,font='Georgia.ttf',limit=770)
text(72,379,'Leave a thread to return to.',32,MINT,font='Georgia.ttf',limit=770)
line([(72,503),(1128,503)],'#486368')
text(72,547,'For the record—and everything that follows.',22,CREAM)
text(915,551,'fieldlight.com/mella',20,MINT)
im.resize((W,H),Image.Resampling.LANCZOS).save(OUT,optimize=True)
print(OUT)
