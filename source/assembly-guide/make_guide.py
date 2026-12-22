from pathlib import Path
import json,math,struct
import numpy as np
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor, Color, white
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import Paragraph,Table,TableStyle
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
ROOT=Path(__file__).resolve().parent;OUT=ROOT.parent/'output/pdf';OUT.mkdir(parents=True,exist_ok=True)
V=ROOT/'visuals';P=ROOT/'Orbit-P08C-Sliced-Checkpoint'
for n,f in [('Body','DejaVuSans.ttf'),('Bold','DejaVuSans-Bold.ttf')]:pdfmetrics.registerFont(TTFont(n,'/usr/share/fonts/truetype/dejavu/'+f))
INK=HexColor('#24202B');RED=HexColor('#A82451');PINK=HexColor('#F3ADC6');BLUE=HexColor('#207ADF');MUTED=HexColor('#625F68');BG=HexColor('#FAF7F8');GREEN=HexColor('#216549');AMBER=HexColor('#8D5420')
W,H=612,792;M=36;CW=540
c=canvas.Canvas(str(OUT/'Orbit-Visual-Assembly-Guide-R1.pdf'),pagesize=(W,H));c.setTitle('Orbit - Visual Assembly Guide R1');c.setAuthor('Orbit project')
labels=json.loads((V/'labels.json').read_text());page=0
styles={}
for size in [9,10,11,12,13,14,16]:
 styles[size]=ParagraphStyle(str(size),fontName='Body',fontSize=size,leading=size*1.38,textColor=INK,spaceAfter=0)
styles['small']=ParagraphStyle('small',parent=styles[10],textColor=MUTED)
alltext=[]
def text(txt,x,y,w=CW,size=12,color=None):
 st=styles[size]
 if color:st=ParagraphStyle('tmp',parent=st,textColor=color)
 p=Paragraph(txt,st);_,h=p.wrap(w,1000);p.drawOn(c,x,H-y-h);alltext.append((page,txt,y,h));return y+h

def box(txt,y,color=GREEN,x=M,w=CW,size=11):
 p=Paragraph(txt,ParagraphStyle('callout',parent=styles[size],textColor=color));_,h=p.wrap(w-24,1000)
 c.setFillColor(Color(color.red,color.green,color.blue,alpha=.08));c.roundRect(x,H-y-h-20,w,h+20,7,fill=1,stroke=0);p.drawOn(c,x+12,H-y-h-10);alltext.append((page,txt,y,h+20));return y+h+20

def head(kicker,title,sub=''):
 global page
 if page:c.showPage()
 page+=1;c.setFillColor(BG);c.rect(0,0,W,H,fill=1,stroke=0)
 c.setFillColor(RED);c.setFont('Bold',10);c.drawString(M,H-30,kicker.upper())
 c.setFillColor(INK);c.setFont('Bold',23);c.drawString(M,H-62,title)
 if sub:text(sub,M,76,size=10,color=MUTED)
 c.setStrokeColor(HexColor('#E7DBE0'));c.line(M,37,W-M,37)
 c.setFont('Body',8);c.setFillColor(MUTED);c.drawString(M,23,'ORBIT P08C / R1   •   P1S 0.6 mm + K1C 0.4 mm');c.drawRightString(W-M,23,str(page))

def img(name,x,y,w,h=None,markers=True):
 h=h or w*.6;path=str(V/(name+'.png'));iw,ih=ImageReader(path).getSize();scale=min(w/iw,h/ih);dw,dh=iw*scale,ih*scale;dx=x+(w-dw)/2;dy=y+(h-dh)/2
 c.drawImage(path,dx,H-dy-dh,dw,dh,mask='auto')
 if markers:
  for num,xy in labels.get(name,{}).items():
   xx=dx+xy[0]*dw;yy=H-(dy+xy[1]*dh)
   c.setFillColor(RED);c.setStrokeColor(white);c.setLineWidth(1.4);c.circle(xx,yy,9,fill=1,stroke=1)
   c.setFillColor(white);c.setFont('Bold',10);c.drawCentredString(xx,yy-3.5,num)
 return y+h

def step(n,title,body,y,x=M,w=CW):
 c.setFillColor(RED);c.circle(x+10,H-y-10,10,fill=1,stroke=0);c.setFillColor(white);c.setFont('Bold',10);c.drawCentredString(x+10,H-y-13.5,str(n))
 yy=text('<b>'+title+'</b>',x+29,y-1,w-29,12);return text(body,x+29,yy+3,w-29,11)+14

def table(rows,widths,y,size=10):
 data=[[Paragraph(str(a),styles[size]) for a in row] for row in rows]
 t=Table(data,colWidths=widths,hAlign='LEFT');t.setStyle(TableStyle([('BACKGROUND',(0,0),(-1,0),HexColor('#EBDDE4')),('ROWBACKGROUNDS',(0,1),(-1,-1),[white,HexColor('#F5F0F3')]),('VALIGN',(0,0),(-1,-1),'TOP'),('LEFTPADDING',(0,0),(-1,-1),8),('RIGHTPADDING',(0,0),(-1,-1),8),('TOPPADDING',(0,0),(-1,-1),6),('BOTTOMPADDING',(0,0),(-1,-1),6),('LINEBELOW',(0,0),(-1,0),.7,RED)]))
 _,h=t.wrap(CW,1000);t.drawOn(c,M,H-y-h);return y+h

def check(txt,y):
 c.setStrokeColor(GREEN);c.setLineWidth(1);c.rect(M+2,H-y-12,10,10,fill=0,stroke=1)
 return text(txt,M+23,y-2,CW-23,11)+11

def arrow(x1,y1,x2,y2,color=RED):
 c.setStrokeColor(color);c.setFillColor(color);c.setLineWidth(2);c.line(x1,H-y1,x2,H-y2)
 a=math.atan2(y2-y1,x2-x1);p=c.beginPath();p.moveTo(x2,H-y2)
 for da in [-.45,.45]:p.lineTo(x2-8*math.cos(a+da),H-y2+8*math.sin(a+da))
 p.close();c.drawPath(p,fill=1,stroke=0)

# 1: immediate action and a finish reference.
head('Start here','Orbit, step by step','Current raspberry + pink build. Follow the numbered pages in order.')
c.drawImage(str(ROOT.parent/'Orbit-Raspberry-Pink.jpg'),M,H-110-325,CW,325,mask='auto')
y=box('<b>For your first run:</b> K1C = <b>K00-spare-checks</b> in blue. P1S = <b>Orbit-P08C-01-Fit-First-R1.3mf</b> in dark PLA. Use the R1 replacement, not the original plate 01.',448)
y=step(1,'Print and check the small tests','Pages 2-5. They identify fit problems before you spend a spool on the case.',y+17)
y=step(2,'Print the remaining parts, then assemble','Pages 6-12. Keep screws loose until their joint is aligned. Left and right always mean <b>as you face the screen</b>.',y)
y=step(3,'Check the finished build on a table','Page 13. Test audio, cables, retention and removal before carrying it.',y)
text('Illustrations use the actual CAD meshes. Parts are separated to show assembly; separation distances are not literal insertion paths. Gray speaker/battery shapes are reference envelopes.',M,713,size=9,color=MUTED)

# 2: identify all nine gauges.
head('Tests / 1','Identify the test pieces','P1S R1 plate 01 has nine pieces. K1C K00 has an extra blue bar and grille swatch.')
img('test_rings',M,105,CW,190)
text('<b>1</b> 130 mm ring &nbsp;&nbsp;&nbsp; <b>2</b> 131 mm ring &nbsp;&nbsp;&nbsp; <b>3</b> 132 mm ring',M,298,size=12)
img('test_small',M,330,CW,245)
rows=[['Number','Piece','What it checks'],['4','Side-profile template','Depth/height silhouette; open corner = cable exit'],['5','100 mm reference bar','Print scale'],['6','R1 open knob sleeve','Fit over the factory volume knob'],['7','Curved mesh swatch','Open holes and connected webs'],['8 + 9','Bridge + round foot','The padded screw adjuster (page 4)']]
table(rows,[55,170,315],585,10)

# 3: scale, rings, outline. Diagrams are explicitly explanatory.
head('Tests / 2','Check both speaker bodies','Do these checks with the speakers unplugged. Keep the drivers and rear radiators untouched.')
y=step(1,'Check the straight bar','Compare the two <b>outer end faces</b> with a ruler: 100 mm. If it is clearly wrong, check that the slicer used 100% scale before judging fit.',108)
y=step(2,'Try the width rings, largest first','Try 132, then 131, then 130. Gently offer each around the widest straight body section. Do not squeeze, tilt to cheat the test, or drag the ring over a driver. Record the smallest freely passing ring.',y)
# schematic width ring and rounded body
cx,cy=164,365;c.setFillColor(HexColor('#E3E5E8'));c.setStrokeColor(MUTED);c.ellipse(cx-60,H-cy-57,cx+60,H-cy+57,fill=1,stroke=1)
c.setStrokeColor(RED);c.setLineWidth(5);c.circle(cx,H-cy,66,fill=0,stroke=1)
text('Width ring: gentle clearance',73,444,205,10)
# exact convex projection of the shaped speaker proxy, drawn beside an outline.
raw=(P/'Reference/measured-speaker-local.stl').read_bytes();n=struct.unpack_from('<I',raw,80)[0];dt=np.dtype([('n','<f4',(3,)),('v','<f4',(3,3)),('a','<u2')]);verts=np.frombuffer(raw,dtype=dt,count=n,offset=84)['v'].reshape(-1,3);pts=sorted(set(map(tuple,verts[:,[1,2]].tolist())))
def hull(points):
 def cr(o,a,b):return (a[0]-o[0])*(b[1]-o[1])-(a[1]-o[1])*(b[0]-o[0])
 lo=[];hi=[]
 for p in points:
  while len(lo)>1 and cr(lo[-2],lo[-1],p)<=0:lo.pop()
  lo.append(p)
 for p in reversed(points):
  while len(hi)>1 and cr(hi[-2],hi[-1],p)<=0:hi.pop()
  hi.append(p)
 return np.array(lo[:-1]+hi[:-1])
hh=hull(pts);hh=(hh-hh.mean(0))*1.04
for extra,col,fill in [(1.09,RED,False),(1,HexColor('#DFE3E7'),True)]:
 path=c.beginPath()
 for i,(x,z) in enumerate(hh*extra):
  getattr(path,'moveTo' if i==0 else 'lineTo')(430+x,H-365+z)
 path.close();c.setStrokeColor(col);c.setFillColor(col);c.setLineWidth(3);c.drawPath(path,fill=int(fill),stroke=1)
text('Side template: align the base',329,444,230,10)
text('Illustrative alignment views; do not measure this page.',M,473,size=9,color=MUTED)
y=step(3,'Check the side template','Hold it beside the speaker, looking square-on from the side. Align the flat base, sloping front and rear cable gap. The body silhouette should remain inside the opening. This tests the outline, not every 3D surface.',501)
y=box('<b>PASS:</b> a ring passes freely on each speaker and both side profiles fit.<br/><b>STOP:</b> none of the rings passes, or the body protrudes outside the profile. Do not enlarge a gauge or modify the speaker to make it pass.',y+3,color=GREEN)
text('Smallest free ring: &nbsp; LEFT ______ mm &nbsp;&nbsp; RIGHT ______ mm<br/>Side profile: &nbsp; LEFT pass / fail &nbsp;&nbsp; RIGHT pass / fail',M,y+15,size=12)

# 4: precise adjustment-stack instruction.
head('Tests / 3','Assemble the tiny adjuster','Use one M3 x 20 screw, one standard M3 nut and a small disc of 2 mm EVA foam.')
img('adjuster',25,118,255,385)
y=122
for n,title,body in [(1,'Screw','M3 x 20. Its head stays ABOVE the bridge.'),(2,'Bridge coupon','The small rectangular piece. It holds the nut.'),(3,'Nut','Slide into the bridge\'s open side pocket; line up its thread with the top hole.'),(4,'Round foot','Small screw seat faces UP. Wide shallow foam recess faces DOWN.'),(5,'Foam disc','Cut about 13 mm across from 2 mm EVA; sit it in the underside recess.')]:
 y=step(n,title,body,y,295,280)
y=step('A','Bring the parts together','Put foam + foot on a firm tabletop. Hold the bridge above the foot. Thread the screw through the bridge nut until its tip just meets the little seat in the foot.',526)
y=step('B','Use only light padded contact','Do not tighten the screw head down against the bridge. Check that the seat remains intact and the screw cannot poke through the foot.',y)
box('<b>Critical check:</b> this existing foot has only about <b>0.2 mm</b> beneath the screw seat. Any pinhole, puncture, crack or visible collapse = STOP before the large shells. Also inspect all four production feet from P1S plate 06; they use a different layer height.',y+1,color=AMBER,size=10)

# 5: knob and grille detail; this is where revised gauge is actually used.
head('Tests / 4','Knob and mesh: the last checks','Use the corrected OPEN sleeve, not the closed puck in the old test plate.')
# standalone crop view of full small-parts image avoided: use actual dedicated sleeve render if available.
if (V/'knob_R1.png').exists():img('knob_R1',M,112,245,175,markers=False)
else:img('test_small',M,112,245,175,markers=False)
img('mesh_test',310,112,265,175,markers=False)
y=step(1,'Slip the R1 sleeve onto the factory knob','Offer the open sleeve by hand. It should engage without force and let the knob rotate through power-off and its range without rubbing the white speaker face. Do not push the sleeve against the speaker to make it fit.',310)
y=step(2,'Remove it gently','Pull the sleeve straight off while supporting the factory knob. This checks its sleeve fit; the full cream cap still gets a clearance check during final assembly.',y)
y=step(3,'Check both curved swatches','Look through the holes against a light. The holes must stay open, the thin webs must connect, and the layers must hold together. A soft brush can remove wisps; do not drill out a failed pattern.',y)
y=box('<b>K00 is a K1C process check in blue Hyper PLA.</b> It does not prove your raspberry filament behaves identically. Inspect the raspberry mesh when it prints. The production pattern is 1.8 mm holes on 2.6 mm pitch.',y+2,color=BLUE)
y=check('Both speaker-width/profile checks pass.',y+18);y=check('Knob sleeve fits and rotates freely.',y);y=check('Adjuster seat stays intact under light contact.',y);y=check('Both printers\' bars and curved swatches look correct.',y)
text('<b>Only after these pass: continue the full-print queues.</b>',M,y+2,size=12,color=GREEN)

# 6: all real fasteners, count reconciled to current BOM.
head('Build / prepare','Sort the hardware first','Reuse the test screw and nut in the final assembly. No extra test hardware is needed.')
rows=[['Fastener','Qty','Used for'],['M3 x 6 button head','6','3 per grille mesh; use 2 mm hex key if applicable'],['M3 x 8 socket head','2','Nameplate'],['M3 x 10 socket head','4','iPad holder / saddle'],['M3 x 12 socket head','6','4 handle roots + 2 battery bridge'],['M3 x 16 socket head','8','4 handle sleeves + 4 battery lid/hold-downs'],['M3 x 20 socket head','13','6 body seams + 2 battery halves + 1 cat + 4 adjusters'],['M3 x 25 socket head','1','iPad latch'],['Standard M3 hex nuts','39','Captive pockets, including the 4 adjuster bridges'],['M3 nyloc nut + flat washer','1 each','Latch pivot only'],['2 mm EVA foam','~100 x 100 mm','4 round foot pads + battery bridge padding']]
y=table(rows,[175,45,320],112,10)
y=box('<b>Tools:</b> 2.5 mm hex key, 2 mm hex key for button heads (confirm your screws), 5.5 mm spanner/nut driver, scissors, soft brush and a small deburring tool. Hand tools only for tightening.',y+16,color=BLUE)
y=step(1,'Clean and preload','Remove brims/supports from holes, sockets and cable openings. Clear the nut pockets without making them larger. Insert captive nuts while their pockets are accessible.',y+17)
text('Paws, cat eyes and nameplate letters are printed color regions. They are not separate decorations to glue on. Blue battery components are concealed; the small speaker fittings stay pink.',M,y+2,size=10,color=MUTED)

# 7: speaker insertion and pads.
head('Build / 1','Load the speakers into the side shells','Parts: P1S 02 + 03 shells; six shims and four feet from P1S 06.')
img('speaker_insertion',M,108,CW,310)
text('<b>1</b> Right shell &nbsp; <b>2</b> Speaker proxy &nbsp; <b>3</b> Base shims &nbsp; <b>4</b> Upper feet &nbsp; <b>5</b> Cable corridor',M,422,size=10)
y=step(1,'Three shims under each speaker','Keep the two side shells separate and leave upper clamp feet out. Place the three small base shims on each speaker\'s internal support seats.',455)
y=step(2,'Cable first, speaker second','Guide the original hardwired leads through the rear-bottom opening. Offer the speaker through the open inner side; the modeled path lifts it about 6 mm before lowering onto its shims. Do not force an unverified path.',y)
y=step(3,'Fit two padded feet per side','Use the same stack as page 4: nut in the fixed bridge, M3 x 20 down to the round foot, foam against rigid housing. Set light anti-rattle contact only. Keep all contact off the driver and rear radiator.',y)
box('<b>Before closing:</b> the right speaker has the volume knob and USB/audio leads. Confirm the actual driver, radiator, knob and cables clear the shell. A successful ring test alone does not prove complete insertion or clearance.',y+1,color=AMBER,size=10)

# 8: join three sections and cartridgesupports.
head('Build / 2','Join the bean and fit the clips','Hardware: six M3 x 20 body screws + six standard nuts. The view below is from the REAR.')
img('bean_join',M,110,CW,267)
text('<b>1</b> Left bean section &nbsp;&nbsp; <b>2</b> Center section &nbsp;&nbsp; <b>3</b> Right bean section',M,383,size=11)
y=step(1,'Bring the three shell sections together','Start all six seam screws into their captive nuts with the central cavity still open: three on each side. Align the seams first, then hand-snug the screws. Keep cables out of every mating edge.',418)
y=step(2,'Add the two removable front clips','Find the pink left and right battery clips on P1S plate 05. Seat their small feet fully in the front sockets; their upper arms point inward toward the battery tray. They go in after the speakers.',y)
y=step(3,'Prepare the cat mounting','Load the cat\'s captive nut before mounting it. Use its one hidden M3 x 20 from inside the right shoulder while access is open. The paws sit directly on the shoulder; do not push on them.',y)
box('Leave the front holder, battery lid and grilles off until the inner fasteners and cable routes are checked. If a screw will not start by hand, re-align it; do not use the screw to pull a misfitting joint closed.',y+2,color=BLUE)

# 9: battery actualshapeexploded.
head('Build / 3','Build and install the battery tray','Parts: K1C K03 + K04; P1S 10. All of these are blue.')
img('battery',M,110,CW,300)
text('<b>1-2</b> Tray halves &nbsp; <b>3</b> V25 reference &nbsp; <b>4</b> Bridge &nbsp; <b>5</b> Optional spacer &nbsp; <b>6</b> Lid',M,414,size=10)
y=step(1,'Join the halves and seat the battery','Join the two blue halves with two M3 x 20 and nuts. Place the intact V25 in the tray with its ports facing the access opening. Use the 6 mm spacer only for the 24 mm-thick V25; omit it for the 30 mm revision.',446)
y=step(2,'Pad and fit the retaining bridge','Place 2 mm foam between bridge and battery. Fit two M3 x 12 into the bridge nuts. Use light retention; the bridge must not bow or squeeze the battery. Check actual port access and plug room.',y)
y=step(3,'Set the cartridge on its supports','Seat the tray in the shell on the fixed rear supports and removable front clips. Route and test the leads before fitting the lid. The four M3 x 16 lid/hold-down screws secure it to the support locations.',y)
box('Store excess cable in loose bends. Keep the speaker rear radiators and cable openings clear. If the battery or plugs prevent the lid seating freely, leave it open and resolve the fit first.',y+1,color=AMBER,size=10)

# 10: handle large actualexplosion.
head('Build / 4','Join and mount the handle','Parts: K1C K01 + K02. Sleeve screws face the BACK of the case.')
img('handle',M,115,CW,280)
text('<b>1</b> Left leg &nbsp; <b>2</b> Crown &nbsp; <b>3</b> Right leg &nbsp; <b>4-5</b> Inner joining sleeves',M,402,size=11)
y=step(1,'Load the sleeve and root nuts first','Each internal sleeve has two M3 nut pockets. Each handle foot has two more. Place the nuts before the surrounding parts hide the pockets.',438)
y=step(2,'Join the three handle segments','Put the curved sleeves inside the two crown joints. Align their screw holes. Start the four M3 x 16 from the back, two per sleeve; align the seams, then hand-snug.',y)
y=step(3,'Attach both feet to the shell','Seat the two broad handle feet in the shoulder seats. From inside the shell, install four M3 x 12 upward into the captive root nuts: two per side. Confirm both feet sit flush.',y)
box('<b>Assembly is not a strength test.</b> Keep the finished case supported underneath during the first checks. Inspect the handle seams and roots for cracking, gaps or movement; do not swing it or give it to the children as a load test.',y+2,color=AMBER,size=10)

# 11:holderactual plus sequencelatch.
head('Build / 5','Fit the holder, nameplate and latch','Parts: P1S 05 + 06 holder pieces; P1S 14 nameplate. Screen stays out for this step.')
img('holder',M,112,CW,292)
text('<b>1-2</b> Holder halves &nbsp;&nbsp; <b>3</b> Nameplate &nbsp;&nbsp; <b>4</b> Swing latch',M,413,size=11)
y=step(1,'Join and dress the holder','Engage the top alignment tongue between the two pink halves. Fit the cream nameplate in the low front recess, with its two nuts loaded into the rear pockets. Install two M3 x 8 from behind.',449)
y=step(2,'Mount the holder on the bean','Align all four holder mounting points with the body\'s captive nuts. Fit four M3 x 10 through the holder. Start all four before hand-snugging; avoid trapping the audio lead.',y)
y=step(3,'Install the upper-right latch','Use M3 x 25, one flat washer under the screw head, and one M3 nyloc in the rear pivot recess. Tighten only enough to remove wobble while the latch still swings freely. Verify engagement through the nylon.',y)
box('With the iPad out, swing the latch 90 degrees open and closed. Its stem must clear the insertion channel when open. Leave the latch open for the tablet test on page 13.',y+2,color=BLUE,size=10)

# 12:actualgrilles.
head('Build / 6','Assemble the grilles and knob','Both the rims AND mesh inserts are raspberry. K05 retains its old dark-grille filename.')
img('grille',M,110,CW,310)
text('<b>1</b> Rim &nbsp;&nbsp; <b>2</b> Mesh insert &nbsp;&nbsp; <b>3</b> M3 x 6 screws &nbsp;&nbsp; <b>4</b> Rear-loading nuts',M,428,size=11)
y=step(1,'Build each grille off the case','Load three standard nuts into the back of each rim. Place the matching mesh into the rim with the dome bulging outward. Fit three M3 x 6 button heads through the mesh. Use only enough force to seat the insert.',465)
y=step(2,'Match the right-hand paw relief','The right rim and mesh have a relief at the top for the cat\'s paws. Keep that notch at the top. Do not swap the left and right inserts or distort the mesh to align it.',y)
y=step(3,'Snap in the rims, then try the cream cap','Press around the supported rim until the retaining tabs seat; never press the thin mesh center. Slip the cream cap over the factory knob and check that it turns through off/full range without rubbing.',y)
box('Check a clear gap behind the dome and around the cat paws. Stop if a tab cracks, the grille touches the driver, or the cap needs force. Do not hide a loose or broken attachment inside the case.',y+1,color=AMBER,size=10)

# 13: wiring, tabletuse andfinalchecks.
head('Finish','Connect, test, then use','Use the existing Creative cables. No soldering, extra amplifier or loose battery wiring.')
# Three-node connection diagram, connectors named explicitly.
for x,y,w,h,title,col in [(45,115,165,58,'iPad headphone jack',PINK),(340,115,225,58,'RIGHT Creative speaker',HexColor('#E4B0C0')),(45,233,165,58,'Voltaic V25 USB-A',HexColor('#BDD6F6')),(340,233,225,58,'LEFT Creative speaker',HexColor('#E4B0C0'))]:
 c.setFillColor(col);c.roundRect(x,H-y-h,w,h,7,fill=1,stroke=0);text('<b>'+title+'</b>',x+10,y+15,w-20,11)
arrow(211,145,337,145);text('3.5 mm audio',219,116,115,9)
arrow(210,262,326,262);arrow(326,262,326,175);text('USB-A power',220,278,110,9)
arrow(453,175,453,230);text('Fixed speaker cable',460,192,110,9)
text('Diagram shows connections, not exact wire positions. Route both USB and audio leads through the right speaker\'s rear-bottom cable path.',M,311,size=10,color=MUTED)
img('ipad_removal',M,346,245,190)
text('<b>Insert / remove</b><br/>Open the latch. Slide the iPad from the TOP along the tilted rails. Close the latch over its bezel. For removal, unplug audio (and charging, if connected), open the latch, then slide upward. Do not pull on a cable.',302,355,272,11)
y=check('Power bank turns on; speakers power on/off and volume works.',562)
y=check('Audio comes from both speakers; no buzz, rattle or blocked radiator.',y)
y=check('No cable is pinched; battery charging plug remains accessible.',y)
y=check('Tablet slides freely, latch retains the bezel, and glass/buttons stay clear.',y)
y=check('All attachments stay seated. Weigh the completed case: target at most 2.5 kg.',y)
box('<b>First use:</b> keep it on a table and support the base when moving it. These fit and function checks do not establish drop resistance or carrying strength.',y+1,color=BLUE,size=10)

# 14: benchindex noreaderhuntingplates.
head('Reference','Which plate has which pieces?','Keep this page beside the printers. Old filenames still use mint/plum/dark.')
rows=[['Printer / plate','Current color','Parts'],['K1C K00','Blue','100 mm bar + mesh swatch'],['P1S 01 R1','Dark','All 9 test pieces, including OPEN knob sleeve'],['P1S 02 / 03','Raspberry / cream','Left shell / right shell with printed paws'],['K1C K06','Raspberry','Bean center'],['P1S 05','Pink','Left holder + BOTH removable battery clips'],['P1S 06','Pink','Right holder + latch + 6 shims + 4 round feet'],['K1C K01 / K02','Pink','Handle left/crown / right + both sleeves'],['K1C K03 / K04','Blue','Left / right battery tray'],['P1S 10','Blue','Battery lid, bridge, optional 6 mm spacer'],['K1C K07 / K08','Raspberry','Left / right grille rims'],['K1C K05','Raspberry','Both grille mesh inserts'],['P1S 13','Black + cream','Cat with printed eyes'],['P1S 14','Cream + black','Nameplate with text + knob cap']]
y=table(rows,[120,115,305],111,10)
y=box('<b>One raspberry spool:</b> finish P1S 02 + 03 before moving that spool to K1C K06, K07, K08, then K05.<br/><b>Do not print</b> old P1S 04, 07, 08, 09, 11 or 12; the K1C replaces them.',y+15,color=BLUE,size=10)
text('Source: actual P08C meshes, current two-printer audit, and R1 cuff geometry checks. Physical fit remains to be proven by your prints. This guide supersedes the original closed-knob-gauge instruction only; it does not certify the overall assembly.',M,y+14,size=9,color=MUTED)

c.save()
(OUT/'guide-layout-audit.json').write_text(json.dumps({'pages':page,'text_blocks':len(alltext),'overflow':[{'page':pg,'y':y,'height':h,'text':txt[:70]} for pg,txt,y,h in alltext if y+h>748]},indent=2))
print('Guide pages',page,'overflow',[(pg,round(y+h)) for pg,txt,y,h in alltext if y+h>748])
