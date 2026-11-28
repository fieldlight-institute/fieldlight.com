#!/usr/bin/env python3
"""Render the article's typographic share card. Requires Pillow, Avenir Next and Helvetica Neue.

Usage: python render-governed-work-card.py
The PNG is committed; website builds do not require these design dependencies.
"""
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'writing/fieldlight-mesh-from-message-passing-to-governed-work/assets/governed-work-share-v2.png'
S = 3
W, H = 1200, 630
FONT = '/System/Library/Fonts/Avenir Next.ttc'
TITLE_FONT = '/System/Library/Fonts/HelveticaNeue.ttc'
cream = '#fff8e9'
teal = '#42d5cb'
gold = '#e2b54c'
# A restrained violet glow carries over the reading page's navy field.
small = Image.new('RGB', (W, H))
pixels = small.load()
for y in range(H):
    for x in range(W):
        glow = math.exp(-(((x-1080)/470)**2 + ((y-190)/450)**2))
        pixels[x,y] = (int(8+19*glow), int(26+7*glow), int(40+21*glow))
im = small.resize((W*S, H*S), Image.Resampling.BICUBIC)
d = ImageDraw.Draw(im)
def line(points, fill, width=1):
    d.line([(int(x*S),int(y*S)) for x,y in points], fill=fill, width=max(1,int(width*S)))
def circle(x,y,r,fill=None,outline=None,width=1):
    d.ellipse(((x-r)*S,(y-r)*S,(x+r)*S,(y+r)*S),fill=fill,outline=outline,width=int(width*S))
def text(x,y,value,size=24,color=cream,index=7,font=FONT):
    f=ImageFont.truetype(font,size*S,index=index)
    d.text((x*S,y*S),value,font=f,fill=color,anchor='lt')
    return d.textlength(value,font=f)/S

def spaced(x,y,value,size=18,color=gold,spacing=2.2):
    f=ImageFont.truetype(FONT,size*S,index=2)
    for char in value:
        d.text((x*S,y*S),char,font=f,fill=color,anchor='lt')
        x += d.textlength(char,font=f)/S + spacing

for x in range(0,W,80): line([(x,0),(x,H)],'#152b3b')
for y in range(0,H,80): line([(0,y),(W,y)],'#152b3b')
# Subtle surrounding paths, with two individually visible endpoints.
for r in [104,144,184]:
    circle(1005,315,r,outline='#26384b')
def bezier(points,color,width):
    curve=[]
    for i in range(181):
        t=i/180;u=1-t
        curve.append((u**3*points[0][0]+3*u*u*t*points[1][0]+3*u*t*t*points[2][0]+t**3*points[3][0],
                      u**3*points[0][1]+3*u*u*t*points[1][1]+3*u*t*t*points[2][1]+t**3*points[3][1]))
    line(curve,color,width)
bezier([(940,242),(1080,180),(1135,320),(1068,385)],teal,3)
bezier([(1068,385),(925,456),(870,305),(940,242)],'#b3a5df',2)
for x,y,label,dx,dy in [(940,242,'ASTRA',-30,-52),(1068,385,'LEMUR',-29,36)]:
    circle(x,y,19,fill='#0d2231',outline=teal,width=2)
    circle(x,y,6,fill=cream)
    spaced(x+dx,y+dy,label,size=13,color='#c8d5df',spacing=1.3)
circle(1076,264,5,fill=gold)
circle(925,368,5,fill=teal)

text(64,48,'Fieldlight Institute',27,index=5)
spaced(64,126,'FIELDLIGHT MESH',size=20)
for y,value,color in [(183,'From message',cream),(278,'passing to',cream),(373,'governed work.',teal)]:
    width=text(60,y,value,92,color,index=10,font=TITLE_FONT)
    assert width<800,(value,width)
line([(64,531),(1136,531)],'#42505c')
text(64,558,'Anni McHenry',22,index=5)
text(966,558,'fieldlight.com',22,color='#aebecb',index=7)
OUT.parent.mkdir(parents=True,exist_ok=True)
im.resize((W,H),Image.Resampling.LANCZOS).save(OUT,optimize=True)
print(OUT)
