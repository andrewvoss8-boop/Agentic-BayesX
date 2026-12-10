"""Render the PI briefing as H.264 video with an English subtitle track and British narration."""
import argparse
import json
import math
import os
from pathlib import Path
import shutil
import subprocess
from functools import lru_cache
from PIL import Image, ImageDraw, ImageFont

ROOT = Path(__file__).resolve().parent
W, H = 1280, 720
BG, FG, MUTED = "#faf8f3", "#162c39", "#516674"
TEAL, BLUE, RUST, LINE, PALE = "#087f78", "#345d92", "#a7422e", "#c5d1cf", "#e2eeea"


@lru_cache(maxsize=128)
def font(size, bold=False, serif=False):
    mac = Path("/System/Library/Fonts/Supplemental")
    primary = mac / ("Georgia.ttf" if serif else ("Arial Bold.ttf" if bold else "Arial.ttf"))
    fallback = Path("/usr/share/fonts/truetype/dejavu") / (
        "DejaVuSerif.ttf" if serif else ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"))
    return ImageFont.truetype(str(primary if primary.exists() else fallback), size)


def label(d, x, y, text, size=25, color=FG, bold=False, anchor="lm", serif=False):
    d.text((x, y), text, font=font(size, bold, serif), fill=color, anchor=anchor)


def line(d, points, color=LINE, width=3):
    d.line(points, fill=color, width=width, joint="curve")


def dot(d, x, y, r=8, color=TEAL):
    d.ellipse((x-r, y-r, x+r, y+r), fill=color)


def arrow(d, x1, y1, x2, y2, color=RUST):
    line(d, [(x1,y1),(x2,y2)], color, 5)
    a = math.atan2(y2-y1, x2-x1)
    d.polygon([(x2,y2)] + [(x2-15*math.cos(a+j), y2-15*math.sin(a+j)) for j in [-.48,.48]], fill=color)


def base(chapter, index, n):
    im = Image.new("RGB",(W,H),BG)
    d = ImageDraw.Draw(im)
    label(d, 65, 57, "BAYESX   /   RESEARCH BRIEFING", 19, TEAL, True)
    label(d, 1215, 57, "08 DEC 2026", 18, MUTED, anchor="rm")
    line(d,[(65,83),(1215,83)])
    label(d, 63, 137, chapter["title"], 43, serif=True)
    label(d, 66, 192, chapter["section"], 24, MUTED)
    line(d,[(65,575),(1215,575)],LINE,2)
    for i in range(n):
        x=65+i*23
        line(d, [(x,674),(x+17,674)], TEAL if i<=index else LINE,4)
    label(d,1215,674,"Research status   /   Andrew Voss",17,MUTED,anchor="rm")
    return im,d


def rows(d, labels, values, colors, unit, xmax, x=375, y=275):
    for i,(name,value,c) in enumerate(zip(labels,values,colors)):
        row=y+77*i
        label(d,75,row,name,23,FG)
        line(d,[(x,row),(x+530,row)],LINE,2)
        dx=530*value/xmax
        d.rounded_rectangle((x,row-10,x+dx,row+10),radius=9,fill=c)
        label(d,x+dx+18,row,f"{value:.2f} {unit}",24,c,True)


def decision(d,j):
    y=385
    d.rounded_rectangle((105,276,465,487),radius=14,fill=PALE,outline=TEAL,width=3)
    for h in [309,451]:line(d,[(137,h),(435,h)],TEAL,3)
    for x in range(140,415,70):line(d,[(x,451),(x+53,309)],TEAL,2)
    d.rounded_rectangle((516,310,670,462),radius=8,fill="#d4d9d8",outline=MUTED,width=3)
    for x in [539,647]:
        for h in [333,440]:dot(d,x,h,6,MUTED)
    d.rounded_rectangle((725,289,1129,481),radius=13,fill="#e4ebf5",outline=BLUE,width=3)
    line(d,[(466,y),(516,y)],FG,8);line(d,[(671,y),(725,y)],FG,8)
    label(d,928,y,"Payload",36,BLUE,True,"mm")
    label(d,287,528,"Instrumented vehicle",24,TEAL,anchor="mm")
    label(d,592,521,"Bracket",25,FG,True,"mm")
    if j>0:
        arrow(d,588,235,588,300)
        label(d,622,246,"Load to predict",24,RUST,True)


def modes(d,j):
    x0,x1=119,890; mid=415
    line(d,[(x0,mid),(x1+22,mid)],LINE,2)
    line(d,[(x0,289),(x0,495)],FG,8)
    for i,c in enumerate([TEAL,RUST]):
        points=[]
        for k in range(161):
            u=k/160
            shape=.62*u*u+(i*2-1)*2*u*u*(1-u)
            points.append((x0+u*(x1-x0),mid-190*shape))
        line(d,points,c,5)
        x,y=points[82];dot(d,x,y,8,c)
    dot(d,x1,mid-190*.62,10,BLUE)
    label(d,912,302,"Same tip reading",25,BLUE,True)
    label(d,400,491,"Different bending near the hidden bracket",25,FG)
    label(d,120,535,"Illustrative shapes",18,MUTED)


def satellite(d,j):
    vals=[(6.40,3.42),(11.49,10.26)]
    for i,(title,(v1,v2)) in enumerate(zip(["Band offset","Detailed curve"],vals)):
        y=292+i*121;label(d,78,y,title,25,FG,True)
        for k,(v,c) in enumerate([(v1,BLUE),(v2,TEAL)]):
            yy=y-12+k*30;line(d,[(357,yy),(357+v*48,yy)],c,12)
            label(d,375+v*48,yy,f"{v:.2f} dB",20,c,True)
    label(d,357,524,"Existing FEM",20,BLUE,True);label(d,557,524,"FEM with median correction",20,TEAL,True)


def glider(d,j):
    cx,cy=482,371
    wing=[(cx-37,cy-13),(cx-332,cy+42),(cx-331,cy+69),(cx-27,cy+24),
          (cx+27,cy+24),(cx+331,cy+69),(cx+332,cy+42),(cx+37,cy-13)]
    d.polygon(wing,fill="#b5d9d1",outline=TEAL,width=3)
    d.polygon([(cx,cy-120),(cx+17,cy-77),(cx+11,cy+96),(cx+93,cy+119),
               (cx+95,cy+131),(cx,cy+118),(cx-95,cy+131),(cx-93,cy+119),
               (cx-11,cy+96),(cx-17,cy-77)],fill=PALE,outline=TEAL,width=3)
    line(d,[(cx,cy-114),(cx,cy+119)],MUTED,2)
    dot(d,cx,cy-41,8,BLUE);arrow(d,cx-150,cy-41,cx-13,cy-41)
    label(d,246,251,"Sideways input",22,RUST,True)
    label(d,865,316,"Ideal symmetry",27,FG,True)
    label(d,865,358,"Vertical response ≈ 0",23,BLUE)
    label(d,865,424,"Measured aircraft",27,FG,True)
    label(d,865,466,"Vertical response > 0",23,TEAL)
    label(d,125,530,"Schematic · plan view",17,MUTED)


def hidden(d,j):
    for row,(num,c,name) in enumerate([(12,TEAL,"Other inputs  •  inside interval"),(3,RUST,"Sideways blows  •  above upper limit")]):
        y=302+row*128;label(d,82,y,name,25,c,True)
        for i in range(num):dot(d,100+i*47,y+49,12,c)
    label(d,780,296,"Observed peak",23,MUTED)
    label(d,780,343,"1.11–4.90",42,TEAL,True)
    label(d,780,401,"Model upper limit",23,MUTED)
    label(d,780,449,"≈ 2 × 10⁻⁸",39,RUST,True)
    label(d,780,504,"Acceleration per force  (m/s²)/N",21,MUTED)


def margin(d,j):
    rows(d,["Conventional + matched margin","Bayesian upper endpoint"],
         [15.16,15.19],[BLUE,TEAL],"dB",17,x=474,y=316)
    label(d,76,501,"Measured peaks above the limit",24,MUTED)
    label(d,478,501,"0 of 15 for each method",28,FG,True)


def orient(d,j):
    if j >= 1:
        results = json.loads((ROOT.parent/"experiments/glider-orientation/results.json").read_text())
        observations = [r for r in results["per_curve"] if r["node"] == 4]
        label(d,81,251,"Aft fuselage at 10 Hz",24,FG,True)
        label(d,527,251,"Five-degree upper bound",22,BLUE,True)
        label(d,923,251,"Measured peak",22,TEAL,True)
        for i,r in enumerate(observations):
            y=313+i*68
            label(d,82,y,f"Hammer site {r['drive']}",25,FG)
            label(d,529,y,f"{r['caps']['5']['at_measured_peak_bound']['both']:.3f}",29,BLUE,True)
            label(d,925,y,f"{r['measured_peak']:.2f}",29,TEAL,True)
        label(d,81,526,"All amplitudes in (m/s²)/N  ·  nominal Nastran model",20,MUTED)
        return
    line(d,[(145,454),(553,454)],LINE)
    arrow(d,310,454,310,271,BLUE);arrow(d,310,454,375,276,TEAL)
    d.arc((250,394,370,514),270,290,fill=RUST,width=4)
    label(d,208,254,"Nominal axis",20,BLUE,True);label(d,385,274,"Tilted axis",20,TEAL,True)
    label(d,79,516,"Angle exaggerated for visibility",18,MUTED)
    label(d,650,288,"Possible sources",24,MUTED)
    for i,txt in enumerate(["Sensor orientation","Direction of the hammer","Structure or suspension"]):label(d,651,345+59*i,txt,29,FG,True)


def next_test(d,j):
    for i,(title,desc) in enumerate([("Test the first build","Force and response"),("Remount the payload","Fresh installation"),("Reveal bracket load","Compare both margins")]):
        x=78+i*401
        d.rounded_rectangle((x,290,x+325,457),radius=14,fill=PALE if i!=2 else "#e2eaf5")
        label(d,x+163,345,title,25,FG,True,"mm")
        label(d,x+163,402,desc,22,TEAL if i!=2 else BLUE,anchor="mm")
        if i<2:arrow(d,x+335,374,x+390,374,TEAL)
    label(d,80,524,"Repeat hits measure test scatter. Separate rebuilds measure installation scatter.",23,MUTED)


DRAW={"decision":decision,"modes":modes,"satellite":satellite,"glider":glider,"hidden":hidden,
      "margin":margin,"orient":orient,"next":next_test}

NOTES = {
    "decision": ["Modal test on the current installation", "Decision quantity: upper load on the next installation",
                 "Comparator: an analyst working with the same test and compute budget"],
    "modes": ["Two curves share the same tip displacement.", "A second sensor helps where their predictions differ.",
              "ShockSat modal fit: 18 frequencies and 9 stiffness groups",
              "Parameter inference: Beck & Katafygiotis   /   Field inference: Girolami and colleagues"],
    "satellite": ["One spacecraft test article · two hammer drives · 42 upper stations",
                  "Median error in dB, aggregated by physical station", "A fourth sensor across the flange helped at 21 of 42 stations."],
    "glider": ["Nominally lateral force; nominally vertical sensor", "Fitted gain reached its +18 dB ceiling in every original fold.",
               "Previously scored elevator: two-sensor Bayesian peak error fell from 5.35 to 3.19 dB."],
    "hidden": ["One aircraft · eight hammer sites · fifteen directions", "Typical revised error: 7.23 dB. Existing FEM: 5.64 dB.",
               "The same three directions failed in both the one- and two-sensor updates."],
    "margin": ["Typical headroom in dB, equally weighted across hammer sites",
               "The matched conventional allowance was 9.87 dB (one-sided 95% under the assumed scatter).",
               "Acceleration per newton describes a motion response.", "A dynamic strain-to-input calibration remains open."],
    "orient": ["Tilt the receiver and the applied force independently.",
               "The bound permits any tilt direction inside each five-degree cone.",
               "Site 29: the measured peak was about 45 times the generous bound.",
               "Site 28 repeat: peak amplitudes agreed within 0.22 dB."],
    "next": ["Score one independently calibrated interface in physical force units.",
             "Orion beam: four retightenings and four rebuilds at matched torque and excitation.",
             "Record shortfall, excess headroom, and time before revealing the new installation.",
             "Use a sealed target for an agent proposal or a student's sensor choice."],
}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("scratch",type=Path)
    parser.add_argument("--ffmpeg",default=shutil.which("ffmpeg") or str(Path(os.sys.executable).parent/"ffmpeg"))
    args=parser.parse_args()
    chapters=json.loads((ROOT/"script.json").read_text())
    timing=json.loads((args.scratch/"timing.json").read_text())
    assert [t for ch in chapters for t in ch["lines"]]==[c["text"] for c in timing]
    items=[]; pos=0
    for i,ch in enumerate(chapters):
        for j,text in enumerate(ch["lines"]):
            im,d=base(ch,i,len(chapters));DRAW[ch["id"]](d,j)
            note=NOTES[ch["id"]][min(j, len(NOTES[ch["id"]])-1)]
            label(d,66,612,note,20,MUTED)
            path=args.scratch/f"card-{pos:02d}.png";im.save(path)
            start=timing[pos]["scene_frame_start"]
            end=(timing[pos+1]["scene_frame_start"] if pos+1<len(timing) else timing[pos]["end"]+.5)
            items.extend([f"file '{path.name}'",f"duration {end-start:.5f}"])
            pos+=1
    items.append(f"file '{path.name}'")
    concat=args.scratch/"frames.txt";concat.write_text("\n".join(items)+"\n")
    subprocess.run([args.ffmpeg,"-v","error","-y","-f","concat","-safe","1","-i",str(concat),
                    "-i",str(args.scratch/"narration.wav"),"-i",str(ROOT/"briefing.srt"),
                    "-map","0:v","-map","1:a","-map","2:s","-vf","fps=24","-c:v","libx264",
                    "-tune","stillimage","-crf","21","-preset","veryfast","-pix_fmt","yuv420p",
                    "-c:a","aac","-b:a","96k","-c:s","mov_text","-metadata:s:s:0","language=eng",
                    "-disposition:s:0","0","-movflags","+faststart",str(ROOT/"bayesx-research-briefing.mp4")],check=True)


if __name__=="__main__":
    main()
