from pathlib import Path
import os
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont
import numpy as np, soundfile as sf, json, math, subprocess, sys
P=Path(os.environ['BEAM_FILM_WORK'])
OUT=P/'rendered'
OUT.mkdir(exist_ok=True)
ff=os.environ.get('FFMPEG', 'ffmpeg')
c=json.loads((P/'cues.json').read_text());ex=json.loads((P/'extra.json').read_text())
audio,sr=sf.read(P/'narration.wav');assert sr==24000
order=[(x,audio[round(x['start']*sr):round(x['end']*sr)]) for x in c]
order[6:6]=[(ex[i],sf.read(P/f'extra-{i}.wav')[0]) for i in (0,1)]
order.insert(-2,(ex[2],sf.read(P/'extra-2.wav')[0]))
offset=0; cues=[]; waves=[]; seen={}
for line,wav in order:
    scene=line['scene']; counter=seen.get(scene,0);seen[scene]=counter+1
    cue=dict(line);cue['j']=counter;cue['start']=offset/sr;cue['speech_start']=cue['start']+line['speech_start']-line['start'];cue['speech_end']=cue['start']+line['speech_end']-line['start'];offset+=len(wav);cue['end']=offset/sr
    cues.append(cue);waves.append(wav)
sf.write(P/'soundtrack.wav',np.concatenate(waves),sr)
def stamp(s):
    ms=round(1000*s);return f'{ms//3600000:02}:{ms//60000%60:02}:{ms//1000%60:02},{ms%1000:03}'
(OUT/'where-would-you-put-the-sensor.srt').write_text('\n\n'.join(f"{i+1}\n{stamp(q['speech_start'])} --> {stamp(q['end']-.04)}\n{q['text']}" for i,q in enumerate(cues))+'\n')
W,H=1280,720
BG='#101820'; GRID='#1c2a35';FG='#eef2ed';MUT='#a6b7c2';TEAL='#58d6ca';GOLD='#ffc16e';RED='#fa8792';BLUE='#8faffb';DIM='#455663'
sans = os.environ.get('BEAM_SANS_FONT', '/System/Library/Fonts/Avenir Next.ttc')
serif = os.environ.get('BEAM_SERIF_FONT', '/System/Library/Fonts/Supplemental/Georgia.ttf')
@lru_cache(100)
def font(size,kind='sans'):
    return ImageFont.truetype(serif if kind=='serif' else sans,size,index=0)
def label(d,xy,s,size=26,col=FG,anchor='la',kind='sans'):
    d.text(xy,s,font=font(size,kind),fill=col,anchor=anchor,stroke_width=0)
def dot(d,x,y,r,c,inside=None):
    d.ellipse((x-r,y-r,x+r,y+r),fill=inside or c,outline=c,width=3)
def arrow(d,x0,y0,x1,y1,c,width=3):
    d.line((x0,y0,x1,y1),fill=c,width=width)
    a=math.atan2(y1-y0,x1-x0)
    d.polygon([(x1,y1)]+[(x1-13*math.cos(a+b),y1-13*math.sin(a+b)) for b in (-.43,.43)],fill=c)
def ease(x):
    x=min(1,max(0,x));return x*x*(3-2*x)
base=Image.new('RGB',(W,H),BG);g=ImageDraw.Draw(base)
for x in range(52,1240,56):
    for y in range(146,538,56):g.ellipse((x,y,x+1,y+1),fill=GRID)
g.line((68,554,1212,554),fill=DIM,width=1)
head={'question':'The bracket with no sensor','mesh':'A model you can tap','rhythm':'One rhythm, two amplitudes','nasa':'What the satellite test showed','beam':'Where is the hidden dot?','shapes':'Two ways to reach the same tip','weights':'Which shape earns more weight?','target':'Predict a different dot','plan':'Your experiment','finish':'From a ruler to a spacecraft','agent':'Can an agent diagnose the joint?'}
sub={'question':'Spacecraft dynamics','mesh':'Finite elements','rhythm':'Frequency and mode shape','nasa':'NASA ShockSat  /  drive 11101 X  /  response 9203 Z','beam':'A tabletop version','shapes':'Illustrative shapes','weights':'An invented measurement','target':'A blind prediction','plan':'One ruler, one phone, one hidden target','finish':'The connection','agent':'Agentic finite element modelling'}
@lru_cache(64)
def header(sc):
    im=base.copy();d=ImageDraw.Draw(im);label(d,(68,34),sub[sc],23,TEAL);label(d,(67,65),head[sc],49,kind='serif');return im
def line_y(u,mode):return u if mode=='rotate' else u*u*(3-u)/2
def beam(d,sc,j,u,t):
    ax,rx,zero,scale=115,953,447,22
    if sc=='beam':amp=8*(ease(u*2.5) if j==0 else 1)
    else:amp=8
    d.line((ax,zero,rx+20,zero),fill=DIM,width=2)
    d.line((ax,zero-44,ax,zero+42),fill=FG,width=5)
    for z in range(-38,42,12):d.line((ax-15,zero+z+10,ax-2,zero+z-3),fill=MUT,width=2)
    label(d,(ax,zero+45),'support',22,MUT,anchor='ma')
    yy=zero-amp*scale
    dot(d,rx,zero,5,DIM);dot(d,rx,yy,8,FG);label(d,(rx+18,yy-6),'8 mm' if amp>7.97 else f'{amp:.1f} mm',25,FG)
    if sc=='beam':
        if j==0:
            pt=[(ax+(rx-ax)*k/160,zero-amp*scale*line_y(k/160,'bend')) for k in range(161)]
            d.line(pt,fill=TEAL,width=5)
        else:
            d.rounded_rectangle((243,231,842,466),14,fill='#192733',outline=DIM,width=2)
            label(d,(545,332),'?',66,GOLD,anchor='mm',kind='serif')
        return
    target=.75 if sc=='target' else .5
    for mode,col,show in [('rotate',GOLD,True),('bend',TEAL,j>=1 or sc=='target')]:
        if not show:continue
        progress=ease(u*2.6) if (sc=='shapes' and ((mode=='rotate' and j==0) or (mode=='bend' and j==1))) else 1
        path=[(ax+(rx-ax)*k/180,zero-8*scale*line_y(k/180,mode)) for k in range(1+round(180*progress))]
        if len(path)>1:d.line(path,fill=col,width=5)
        tx=ax+(rx-ax)*target;ty=zero-scale*8*line_y(target,mode)
        if progress>=target:
            dot(d,tx,ty,7,col)
            if sc=='shapes':label(d,(tx-13,ty+(-32 if mode=='rotate' else 15)),('4.0 mm' if mode=='rotate' else '2.5 mm'),23,col,anchor='ra')
    xx=ax+(rx-ax)*target
    for yy in range(zero+9,zero+27,7):d.line((xx,yy,xx,yy+3),fill=MUT,width=2)
    label(d,(xx,zero+35),'three quarters' if sc=='target' else 'halfway',23,MUT,anchor='ma')
    if sc=='shapes':
        label(d,(141,166),'rotation',25,GOLD)
        if j>=1:label(d,(345,166),'bending',25,TEAL)
    else:
        label(d,(140,173),'Rotation   6.00 mm',25,GOLD);label(d,(490,173),'Bending   5.06 mm',25,TEAL)
        if j==1:label(d,(1050,406),'Reveal it',26,FG,anchor='ma');label(d,(1050,439),'on film',24,MUT,anchor='ma')
def spacecraft(d,t,sc,j,u):
    vib=math.sin(4*t)*2.6
    for part,(x0,x1) in enumerate([(242,615),(625,1004)]):
        y0,y1=263+vib*part,390+vib*part
        d.polygon([(x0,y0),(x1,y0),(x1+30,y0-27),(x0+30,y0-27)],fill='#234550',outline=TEAL,width=2)
        d.polygon([(x1,y0),(x1+30,y0-27),(x1+30,y1-27),(x1,y1)],fill='#20313f',outline=DIM,width=2)
        d.rectangle((x0,y0,x1,y1),fill='#172c39',outline=TEAL,width=3)
        n=5
        for k in range(n):
            x=x0+(x1-x0)*k/n;end=x+(x1-x0)/n
            d.line((x,y0,x,y1,end,y0),fill='#4b737f' if sc!='mesh' else TEAL,width=2)
    for y in (284,370):d.rounded_rectangle((599,y-5,644,y+5),4,fill=GOLD)
    d.line((904,264,904,218,968,218),fill=FG,width=5);d.rounded_rectangle((936,176,1004,217),6,fill='#334a59',outline=FG,width=2)
    dot(d,386,310,9,TEAL);arrow(d,320,435,381,324,TEAL);label(d,(252,441),'sensor',24,TEAL)
    if sc=='mesh' or sc=='agent':
        arrow(d,666,443,624,376,GOLD);label(d,(650,448),'bolted joint',24,GOLD)
    arrow(d,1043,333,917,247,FG);label(d,(1033,347),'bracket',25)
    if sc=='agent' and u>.35:label(d,(566,169),'Which response should change?',27,GOLD,anchor='ma')
def rhythm(d,t,j,u):
    ax,rx,y=115,597,371
    phase=(t*1.8);disp=65*math.sin(phase)
    pts=[(ax+(rx-ax)*k/150,y-disp*line_y(k/150,'bend')) for k in range(151)]
    d.line((ax-2,y-40,ax-2,y+40),fill=MUT,width=5);d.line((ax,y,rx,y),fill=DIM,width=1);d.line(pts,fill=FG,width=4)
    for a,col in ((.5,GOLD),(1,TEAL)):dot(d,ax+(rx-ax)*a,y-disp*line_y(a,'bend'),8,col)
    gx,gy,w=700,342,450
    d.line((gx,gy,gx+w,gy),fill=DIM,width=2);label(d,(gx+w,gy+102),'time',21,MUT,anchor='ra')
    for amp,col in ((68,TEAL),(68*.3125,GOLD)):
        line=[(gx+i,gy-amp*math.sin(phase-(w-i)*.020)) for i in range(w+1)]
        d.line(line,fill=col,width=4);dot(d,*line[-1],6,col)
    label(d,(gx,190),'tip',24,TEAL);label(d,(gx+84,190),'halfway',24,GOLD)
def weights(d,j,u):
    if j==0:label(d,(123,169),'Only the tip is visible',30,FG)
    else:label(d,(123,169),'Halfway reading    3.0 mm',30,FG)
    x,w=410,550
    for i,(name,col) in enumerate([('Rotation',GOLD),('Bending',TEAL)]):
        y=285+i*93;end=[.182425524,.817574476][i]; val=.5+(end-.5)*(ease(u*2.5) if j==2 else 0)
        label(d,(132,y-28),name,30,col);label(d,(132,y+11),['predicts 4.0 mm','predicts 2.5 mm'][i],23,MUT)
        d.rounded_rectangle((x,y-10,x+w,y+13),10,fill='#283640');d.rounded_rectangle((x,y-10,x+w*val,y+13),10,fill=col)
        label(d,(x+w+27,y-21),f'{100*val:.0f}%',36,col)
    label(d,(130,487),'Equal starting odds   •   Reading error SD = 0.5 mm',23,MUT)
def plan(d,j,u):
    opts=[('01','Choose','Mark the ruler','Pick one extra sensor.'),('02','Predict','Cover the target','Write down both estimates.'),('03','Check','Uncover the film','Compare errors across trials.')]
    for i,(n,h,a,b) in enumerate(opts):
        x=73+389*i; y=220; active=j>=i
        col=[TEAL,GOLD,BLUE][i] if active else DIM
        d.line((x,y,x+321,y),fill=col,width=3);label(d,(x,y+25),h,37,col,kind='serif')
        start=x+16
        d.line((start,y+145,start+270,y+145-40),fill=col,width=3)
        for q in (0,.5,.75,1):dot(d,start+270*q,y+145-40*q,6 if q==.75 else 4,FG if active else DIM)
        if i==1:d.rectangle((start+184,y+97,start+222,y+130), fill=BG,outline=GOLD,width=2)
        label(d,(x,y+186),a,24,FG if active else MUT);label(d,(x,y+221),b,20,MUT)
def finish(d,j,u):
    for x,col,title,txt in [(136,TEAL,'On the beam','Displacement at a hidden dot'),(738,GOLD,'On the spacecraft','Load at an instrument bracket')]:
        label(d,(x,225),title,32,col,kind='serif');d.line((x,286,x+395,286),fill=col,width=3);label(d,(x,315),txt,25,FG)
    arrow(d,563,289,688,289,MUT)
    if j==1:label(d,(640,438),'Which extra measurement earns its place?',35,FG,anchor='ma',kind='serif')
nasa=Image.open(Path(__file__).resolve().parents[2] / 'tier4-result' / 'representative-nasa-curve.png').convert('RGB')
# The magnitude panel is shown on its original axes, retaining the frequency tick labels.
nasa=nasa.crop((30,322,1625,1225)).resize((667,378),Image.Resampling.LANCZOS)
def nasaview(im,d,j):
    im.paste(nasa,(71,155));label(d,(776,208),'Measured',28,FG);label(d,(776,247),'black trace',22,MUT)
    label(d,(776,303),'FEM prediction',28,RED);label(d,(776,341),'red trace',22,MUT)
    if j==1:label(d,(776,430),'10.01 dB',40,GOLD,kind='serif');label(d,(776,478),'median across 262 curves',20,MUT)
def wrap(s,lim):
    lines=['']; f=font(29)
    for word in s.split():
        v=(lines[-1]+' '+word).strip()
        if f.getlength(v)>lim:lines.append(word)
        else:lines[-1]=v
    return lines
for q in cues:q['wrap']=wrap(q['text'],1130)
assert max(len(q['wrap']) for q in cues)<=3
def draw(q,u,t):
    sc=q['scene'];j=q['j'];im=header(sc).copy();d=ImageDraw.Draw(im)
    if sc in ('beam','shapes','target'):beam(d,sc,j,u,t)
    elif sc in ('question','mesh','agent'):spacecraft(d,t,sc,j,u)
    elif sc=='rhythm':rhythm(d,t,j,u)
    elif sc=='weights':weights(d,j,u)
    elif sc=='nasa':nasaview(im,d,j)
    elif sc=='plan':plan(d,j,u)
    else:finish(d,j,u)
    yy=633-(len(q['wrap'])-1)*21
    for k,line in enumerate(q['wrap']):label(d,(640,yy+k*42),line,29,FG,anchor='mm')
    return im
proc=subprocess.Popen([ff,'-hide_banner','-loglevel','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s','1280x720','-r','24','-i','pipe:0','-i',str(P/'soundtrack.wav'),'-c:v','libx264','-preset','veryfast','-crf','20','-pix_fmt','yuv420p','-c:a','aac','-b:a','112k','-movflags','+faststart','-metadata','title=Where would you put the next sensor?',str(OUT/'where-would-you-put-the-sensor.mp4')],stdin=subprocess.PIPE)
for q in cues:
    n=round((q['end']-q['start'])*24)
    for k in range(n):
        t=q['start']+k/24
        frame=draw(q,k/n,t)
        if k==n//2:frame.save(P/f"sample-{q['scene']}-{q['j']}.jpg")
        proc.stdin.write(frame.tobytes())
proc.stdin.close();assert proc.wait()==0
(P/'final-cues.json').write_text(json.dumps(cues))
print('Rendered',cues[-1]['end'],'seconds')
