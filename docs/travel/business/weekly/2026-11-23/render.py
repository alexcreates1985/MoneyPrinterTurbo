"""Local silent editorial review renderer. No external service or paid resource."""
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
import json,subprocess
P=Path(__file__).resolve().parent
W,H=1080,1920
regular='/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'
bold='/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'
def text(d,t,y,size=48,color='#f4efdf',heavy=False):
 f=ImageFont.truetype(bold if heavy else regular,size);lines=[];line=''
 for word in t.split():
  candidate=(line+' '+word).strip()
  if d.textlength(candidate,font=f)>640 and line:lines.append(line);line=word
  else:line=candidate
 if line:lines.append(line)
 for line in lines:
  assert d.textlength(line,font=f)<=648
  d.text((540,y),line,font=f,fill=color,anchor='mt');y+=size*1.25
 return y
stories=json.loads((P/'stories.json').read_text());thumbs=[];validation={}
for s in stories:
 weights=[len(c['hook'])+len(c['text']) for c in s['cues']];total=sum(weights);frame=0;paths=[]
 for i,c in enumerate(s['cues']):
  end=round(sum(weights[:i+1])/total*1152);c.update(start=frame/24,end=end/24);duration=(end-frame)/24
  im=Image.new('RGB',(W,H),'#0c2030');d=ImageDraw.Draw(im);accent='#ffbd70' if s['id']=='TD-001' and i>=4 else '#91e3c3'
  text(d,'ALEX / TRAVELDECODED',365,26)
  y=text(d,c['hook'],475,62,accent,True)
  y=text(d,c['text'],max(690,y+65),48)
  assert y<1080,(s['id'],i,y)
  if s['id']=='TD-002' and i in [3,4]:
   v=7.5 if i==3 else 9
   d.rectangle((240,1045,840,1075),fill='#254254');d.rectangle((240,1045,240+60*v,1075),fill=accent)
   d.line((750,1025,750,1090),fill='#f4efdf',width=4)
   text(d,'0–€10 scale • line = €8.50',1105,25)
  text(d,'Evidence checked 23 Nov 2026',1190,27)
  text(d,'REVIEW • NOT APPROVED',1460,28,'#ffbd70')
  f=P/'visuals'/f'{s["id"]}-{i+1:02d}.png';im.save(f);paths.append((f,duration));thumbs.append(im.resize((180,320)))
  frame=end
 concat=P/'review'/f'{s["id"]}-frames.txt';concat.write_text(''.join("file '"+str(f)+"'\nduration "+str(d)+"\n" for f,d in paths)+"file '"+str(paths[-1][0])+"'\n")
 out=P/'review'/f'{s["id"]}-review-r2.mp4'
 subprocess.run(['ffmpeg','-y','-v','error','-f','concat','-safe','0','-i',str(concat),'-vf','fps=24','-frames:v','1152','-c:v','libx264','-preset','ultrafast','-crf','23','-pix_fmt','yuv420p','-movflags','+faststart',str(out)],check=True)
 def ts(t):
  ms=round(t*1000);return f'00:{ms//60000:02d}:{ms//1000%60:02d}.{ms%1000:03d}'
 (P/'stories'/f'{s["id"]}-editorial.vtt').write_text('WEBVTT\n\nNOTE Editorial captions; already burned in. No speech transcript.\n\n'+'\n\n'.join(f"{ts(c['start'])} --> {ts(c['end'])}\n{c['hook']}\n{c['text']}" for c in s['cues']))
 (P/'stories'/f'{s["id"]}.json').write_text(json.dumps(s,indent=2,ensure_ascii=False))
 md=P/'stories'/f'{s["id"]}.md';body=md.read_text();start=body.index('- 00–04s:');end=body.index('\n## Post caption',start)
 body=body[:start]+'\n'.join(f"- {c['start']:.2f}–{c['end']:.2f}s: **{c['hook']}** — {c['text']}" for c in s['cues'])+'\n'+body[end:];body=body.replace('every four seconds','at reading-weighted intervals');md.write_text(body)
 probe=json.loads(subprocess.check_output(['ffprobe','-v','error','-show_streams','-show_format','-of','json',str(out)]));v=probe['streams'][0]
 assert (v['width'],v['height'])==(1080,1920) and len(probe['streams'])==1
 assert 40<=float(probe['format']['duration'])<=55
 validation[s['id']]={'duration_seconds':float(probe['format']['duration']),'resolution':[1080,1920],'fps':v['r_frame_rate'],'audio':False,'max_editorial_chars_per_second':max((len(c['hook'])+len(c['text']))/(c['end']-c['start']) for c in s['cues'])}
(P/'stories.json').write_text(json.dumps(stories,indent=2,ensure_ascii=False))
sheet=Image.new('RGB',(180*6,320*6),'white')
for i,im in enumerate(thumbs):sheet.paste(im,((i%6)*180,(i//6)*320))
sheet.save(P/'review'/'contact-sheet.jpg')
(P/'validation.json').write_text(json.dumps(validation,indent=2));print(json.dumps(validation,indent=2))
