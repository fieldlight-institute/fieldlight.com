#!/usr/bin/env python3
"""Render the share card using Fieldlight's Cardiac Field editorial design family.

Requires Pillow and macOS Georgia/Arial fonts. The PNG is committed, so website
builds do not require these rendering dependencies.
"""
from pathlib import Path
import math
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / 'writing/fieldlight-mesh-from-message-passing-to-governed-work/assets/governed-work-share-v3.png'
S = 3
W, H = 1200, 630
FONTS = Path('/System/Library/Fonts/Supplemental')
CREAM = '#fff8eb'
MUTED = '#a9bbb9'
small = Image.new('RGB', (W, H))
pixels = small.load()
for y in range(H):
    for x in range(W):
        green = math.exp(-(((x-150)/650)**2 + ((y-650)/400)**2))
        violet = math.exp(-(((x-1200)/430)**2 + ((y-30)/380)**2))
        pixels[x,y] = (int(7+9*green+9*violet), int(31+12*green), int(44+11*green+14*violet))
im = small.resize((W*S, H*S), Image.Resampling.BICUBIC)
d = ImageDraw.Draw(im)

def line(points, fill, width=1):
    d.line([(int(x*S),int(y*S)) for x,y in points], fill=fill, width=max(1,int(width*S)))

def text(x,y,value,size=24,color=CREAM,font='Arial.ttf'):
    f=ImageFont.truetype(str(FONTS/font),size*S)
    width=d.textlength(value,font=f)/S
    assert x+width <= 1130, (value,width)
    d.text((x*S,y*S),value,font=f,fill=color,anchor='lt')
    return width

def spaced(x,y,value,size=17,color=MUTED,spacing=2):
    f=ImageFont.truetype(str(FONTS/'Arial.ttf'),size*S)
    for char in value:
        d.text((x*S,y*S),char,font=f,fill=color,anchor='lt')
        x += d.textlength(char,font=f)/S + spacing
    assert x<=1130

# Shared palette, subtle grid, editorial margins and serif typography.
for x in range(0,W,72): line([(x,0),(x,H)],'#14303a',0.5)
for y in range(0,H,72): line([(0,y),(W,y)],'#14303a',0.5)
for x1,x2,color in [(72,168,'#347d6b'),(168,222,'#d5a72e'),(222,296,'#8066cf')]:
    line([(x1,66),(x2,66)],color,6)
spaced(72,103,'FIELDLIGHT MESH',19,'#dbb44e',3)
text(69,187,'From message passing',76,font='Georgia.ttf')
text(69,279,'to governed work.',76,font='Georgia.ttf')
text(72,397,'Authorization, continuity, and the return of evidence.',27,MUTED)
line([(72,492),(1128,492)],'#375159')
spaced(72,540,'FIELDLIGHT INSTITUTE',17,spacing=1.7)
text(72,573,'Anni McHenry',18,MUTED)
text(1014,573,'fieldlight.com',18,MUTED)
OUT.parent.mkdir(parents=True,exist_ok=True)
im.resize((W,H),Image.Resampling.LANCZOS).save(OUT,optimize=True)
print(OUT)
