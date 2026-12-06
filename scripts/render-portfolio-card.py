#!/usr/bin/env python3
"""Render Anni's professional-page share card in its current palette."""
from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
root=Path(__file__).resolve().parents[1]
S=2
im=Image.new('RGB',(1200*S,630*S),'#172f34');d=ImageDraw.Draw(im)
f=Path('/System/Library/Fonts/Supplemental')
def text(x,y,s,size,font='Arial.ttf',color='#faf9f5'):
 ft=ImageFont.truetype(str(f/font),size*S)
 assert d.textlength(s,font=ft)<(1140-x)*S
 d.text((x*S,y*S),s,font=ft,fill=color,anchor='lt')
text(70,65,'Anni McHenry',33,'Georgia.ttf',color='#d5c2aa')
text(70,147,'AI systems, research',65,'Georgia.ttf')
text(70,224,'& delivery.',65,'Georgia.ttf')
text(70,337,'Executive delivery. Economics. Philosophy. Research.',28)
d.line((70*S,438*S,1130*S,438*S),fill='#536266',width=2)
text(70,482,'AI roles & substantial projects',25,color='#e3c3a7')
text(70,552,'fieldlight.com/engage',20,color='#c1d0ca')
im.resize((1200,630),Image.Resampling.LANCZOS).save(root/'assets/work-with-anni.png')
