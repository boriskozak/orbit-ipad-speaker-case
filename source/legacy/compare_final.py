from PIL import Image,ImageOps,ImageDraw,ImageFont
from pathlib import Path
P=Path(__file__).resolve().parent
ref=Image.open(P/'Reference/Concept-1-source.png').convert('RGB').crop((0,274,597,739))
canvas=Image.new('RGB',(1800,1220),'#eee9e2');d=ImageDraw.Draw(canvas)
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf';f=ImageFont.truetype(font,27);small=ImageFont.truetype(font,21)
for j,view in enumerate(['Front','Three-quarter']):
 a=Image.open(P/'Renders'/f'Orbit-P07-Tall-{view}.png').convert('RGB');rr=ImageOps.contain(ref,(600,480));aa=ImageOps.contain(a,(1150,540));y=55+j*585
 canvas.paste(rr,((620-rr.width)//2,y+40));canvas.paste(aa,(635,y+10))
 d.text((35,y-20),'Concept #1 — appearance reference',font=f,fill='#333333');d.text((660,y-20),f'P07 taller handle — actual CAD {view.lower()}',font=f,fill='#333333')
d.text((35,1170),'533 × 202 × 299.5 mm. CAD candidate; physical fit, strength and slicing verification remain open.',font=small,fill='#333333')
canvas.save(P/'Renders/Orbit-P07-Tall-Comparison.png')
