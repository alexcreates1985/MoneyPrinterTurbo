"""Reproduce silent review animatics locally. Python 3, Pillow and FFmpeg only."""
from pathlib import Path
import json, subprocess, textwrap
from PIL import Image,ImageDraw,ImageFont
P=Path(__file__).resolve().parent
font='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
W,H=1080,1920
def centered(d,text,y,size,color,heavy=False):
 f=ImageFont.truetype(bold if heavy else font,size)
 words=text.split();lines=[];line=''
 for w in words:
  cand=(line+' '+w).strip()
  if d.textlength(cand,font=f)>640 and line:lines.append(line);line=w
  else:line=cand
 if line:lines.append(line)
 for l in lines:
  assert d.textlength(l,font=f)<=648,(text,l)
  d.text((540,y),l,font=f,fill=color,anchor='mt');y+=size*1.23
 return y
thumbs=[]
for s in json.loads((P/'stories.json').read_text()):
 files=[]
 for i,(a,b,c) in enumerate(s['beats']):
  im=Image.new('RGB',(W,H),'#0c2030');d=ImageDraw.Draw(im)
  accent='#ffbd70' if s['id']=='TD-001' and i>=3 else '#91e3c3'
  centered(d,'TRAVEL / DECODED',365,25,'#f4efdf')
  y=centered(d,a,490,70,accent,True)
  y=centered(d,b,max(710,y+60),40,'#f4efdf')
  if s['id']=='TD-002' and i in [2,3]:
   # Exact shared 0–10 EUR axis. €8.50 reference line.
   value=7.5 if i==2 else 9
   d.rectangle((240,930,840,975),fill='#254254')
   d.rectangle((240,930,240+600*value/10,975),fill=accent)
   d.line((750,905,750,1000),fill='#f4efdf',width=5)
   centered(d,'0 → €10 scale | line: €8.50',1020,25,'#f4efdf')
  elif s['id']=='TD-001' and i==2:
   d.rectangle((240,940,840,985),fill=accent)
   d.rectangle((240,940,576,985),fill='#7392a3')
   centered(d,'S$28 ride / S$22 unallocated',1020,25,'#f4efdf')
  elif s['id']=='TD-003' and i in [1,2,3]:
   for n in range(3):
    x=330+n*210;d.ellipse((x-24,945,x+24,993),fill=accent if n==i-1 else '#254254')
   centered(d,'Suggested sequence • not a map',1030,25,'#f4efdf')
  centered(d,c,1140,25,'#f4efdf')
  centered(d,'REVIEW • NOT APPROVED • SILENT',1450,25,'#ffbd70')
  path=P/'visuals'/f'{s["id"]}-{i+1:02d}.png';im.save(path);files.append(path)
  thumbs.append(im.resize((216,384)))
 concat=P/'review'/f'{s["id"]}-frames.txt'
 concat.write_text(''.join("file '"+str(p)+"'\nduration 8\n" for p in files)+"file '"+str(files[-1])+"'\n")
 subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(concat),'-t','48','-r','24','-c:v','libx264','-preset','ultrafast','-crf','23','-pix_fmt','yuv420p','-movflags','+faststart',str(P/'review'/f'{s["id"]}-review.mp4')],check=True)
sheet=Image.new('RGB',(216*6,384*3),'white')
for n,im in enumerate(thumbs):sheet.paste(im,((n%6)*216,(n//6)*384))
sheet.save(P/'review'/'contact-sheet.jpg')
print('Rendered 3 silent review animatics and 18 original graphic frames')
