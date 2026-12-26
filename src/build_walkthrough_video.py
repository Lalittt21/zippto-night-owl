"""Render a narrated five-minute walkthrough with Piper, Pillow and FFmpeg.

Install piper-tts, pillow and imageio-ffmpeg. Supply the path to the
en_US-ljspeech-medium.onnx model as the first argument.
"""
import json
import math
import subprocess
import sys
import wave
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont, ImageOps
import imageio_ffmpeg
from piper_tts import PiperVoice
from piper_tts.config import SynthesisConfig
from walkthrough_narration import SCENES

ROOT=Path(__file__).resolve().parents[1]
WORK=ROOT/".venv/walkthrough-video"
OUT=ROOT/"output/video"
W,H=1280,720
NAVY="#102b36"; INK="#eaf5f2"; MUTED="#b1c9cb"; TEAL="#75d9c3"
PURPLE="#aa96ff"; RED="#ff968f"; LINE="#34505a"; PANEL="#183944"
FONTDIR=Path("C:/Windows/Fonts")
FONTFILES={"regular":"segoeui.ttf","bold":"segoeuib.ttf","mono":"consola.ttf"}
FONTS={}
def font(size,kind="regular"):
    key=(size,kind)
    if key not in FONTS:
        FONTS[key]=ImageFont.truetype(str(FONTDIR/FONTFILES[kind]),size)
    return FONTS[key]

def txt(d,xy,s,size=20,color=INK,kind="regular",anchor=None):
    d.text(xy,str(s),font=font(size,kind),fill=color,anchor=anchor)
def box(d,xy,fill=PANEL,outline=LINE,r=16):
    d.rounded_rectangle(xy,radius=r,fill=fill,outline=outline,width=1)
def wrap(d,s,size,width,kind="regular"):
    lines=[]; line=""
    for word in s.split():
        trial=(line+" "+word).strip()
        if line and d.textlength(trial,font=font(size,kind))>width:
            lines.append(line); line=word
        else: line=trial
    if line: lines.append(line)
    return lines
def paragraph(d,xy,s,size,width,color=INK,kind="regular",leading=None):
    x,y=xy
    for line in wrap(d,s,size,width,kind):
        txt(d,(x,y),line,size,color,kind)
        y+=leading or int(size*1.35)
    return y
def stat(d,x,y,w,label,value,sub="",color=TEAL):
    box(d,(x,y,x+w,y+112))
    txt(d,(x+16,y+12),label,16,MUTED)
    txt(d,(x+16,y+32),value,31,color,"bold")
    if sub: txt(d,(x+16,y+79),sub,14,MUTED)
def heading(d,x,y,label):
    txt(d,(x,y),label,15,TEAL,"bold")
def image_panel(im,d,name,caption):
    box(d,(470,158,1240,550))
    shot=Image.open(ROOT/("docs/walkthrough-assets/"+name+".png")).convert("RGB")
    crop={"operations":(35,70,1245,655),"methods":(35,210,1245,815),"experiment":(35,255,1245,825)}[name]
    shot=shot.crop(crop)
    shot=ImageOps.contain(shot,(736,340),Image.Resampling.LANCZOS)
    im.paste(shot,(487+(736-shot.width)//2,171))
    txt(d,(490,518),caption,14,MUTED)
def code_panel(d,path,marker,lines):
    content=(ROOT/path).read_text(encoding="utf-8-sig").splitlines()
    start=next(i for i,line in enumerate(content) if marker in line)
    box(d,(456,158,1240,550))
    txt(d,(474,171),path+"  |  line "+str(start+1),15,TEAL,"bold")
    y=204
    for i,line in enumerate(content[start:start+lines],start+1):
        txt(d,(474,y),str(i).rjust(3),14,MUTED,"mono")
        parts=[line] if d.textlength(line,font=font(15,"mono"))<=704 else []
        if not parts:
            remaining=line
            while remaining:
                n=len(remaining)
                while n>1 and d.textlength(remaining[:n],font=font(15,"mono"))>704: n-=1
                parts.append(remaining[:n]); remaining=remaining[n:]
        for part in parts or [""]:
            txt(d,(520,y),part,15,INK,"mono"); y+=22
        y+=3
def base_scene(i,scene,data,city):
    im=Image.new("RGB",(W,H),NAVY); d=ImageDraw.Draw(im)
    for x in range(0,W,32):
        for y in range(0,560,32):
            d.ellipse((x,y,x+1,y+1),fill="#25414a")
    txt(d,(40,20),"ZIPPTO  /  NIGHT OWL",14,TEAL,"bold")
    txt(d,(1240,20),str(i+1).zfill(2)+" / 10",14,MUTED,"bold","ra")
    txt(d,(40,48),scene["title"],37,INK,"bold")
    txt(d,(40,103),scene["subtitle"],20,MUTED)
    d.line((40,143,1240,143),fill=LINE,width=1)
    if i==0:
        stat(d,40,170,400,"Night orders","29,343","Delivered since launch")
        stat(d,40,294,400,"Night contribution","-₹25.62","Per delivered order",RED)
        stat(d,40,418,400,"Free delivery lift","+14.85%","Night order frequency",PURPLE)
        image_panel(im,d,"operations","Live dashboard  /  Operations")
    elif i==1:
        stages=[("Raw rows",340249),("After exact duplicates",339116),("After mirrored duplicates",336547),("After test removal",335647),("Delivered orders",316981)]
        box(d,(40,158,1240,550))
        heading(d,60,174,"ROW RECONCILIATION")
        for n,(label,value) in enumerate(stages):
            y=207+n*62
            txt(d,(60,y+3),label,18,INK)
            box(d,(348,y+7,1040,y+26),fill=LINE,outline=LINE,r=8)
            box(d,(348,y+7,348+692*value/340249,y+26),fill=TEAL if n==4 else PURPLE,outline=PURPLE,r=8)
            txt(d,(1208,y+1),f"{value:,}",21,INK,"bold","ra")
    elif i==2:
        box(d,(40,158,420,550))
        heading(d,58,177,"TIME CONVERSION")
        txt(d,(58,218),"20:00 UTC",28,INK,"bold")
        txt(d,(58,267)," + 5 hours 30 minutes",17,MUTED)
        txt(d,(58,307),"01:30 IST",28,TEAL,"bold")
        txt(d,(58,356),"Next day · Night",20,PURPLE,"bold")
        paragraph(d,(58,410),"Classify after converting to local time.",18,330,MUTED)
        code_panel(d,"src/analyze_challenge.py","def local_time(",10)
    elif i==3:
        box(d,(40,158,1240,550))
        heading(d,60,174,"CONTRIBUTION PER NIGHT ORDER  /  INR")
        for n,row in enumerate(sorted(city,key=lambda r:float(r["night_contribution_margin_per_order_inr"]))):
            value=float(row["night_contribution_margin_per_order_inr"]); y=212+n*76
            txt(d,(60,y+10),row["city"],21,INK,"bold")
            box(d,(280,y+12,1030,y+34),fill=LINE,outline=LINE,r=8)
            box(d,(280,y+12,280+750*abs(value)/60,y+34),fill=RED,outline=RED,r=8)
            txt(d,(1208,y+4),f"-₹{abs(value):.2f}",23,INK,"bold","ra")
    elif i==4:
        stat(d,40,170,390,"Night on time","80.31%","Day: 66.58%")
        stat(d,40,296,390,"Night AOV","₹475.08","Day: ₹575.30",PURPLE)
        stat(d,40,422,390,"Store nights","912","16 had no deliveries")
        image_panel(im,d,"methods","Live dashboard  /  Cost simulator")
    elif i==5:
        box(d,(40,158,1240,550))
        heading(d,60,176,"CUSTOMER-LEVEL ASSIGNMENT")
        for x,label,value,color in [(60,"Free delivery","21,098",TEAL),(650,"Control","20,902",PURPLE)]:
            box(d,(x,215,x+550,438))
            txt(d,(x+22,240),label,24,MUTED)
            txt(d,(x+22,281),value,46,color,"bold")
            txt(d,(x+22,360),"Assigned customers",19,MUTED)
        txt(d,(60,476),"All 42,000 customers remain in the comparison, including those with zero night orders.",19,INK)
    elif i==6:
        stat(d,40,170,400,"Frequency lift","+14.85%","0.747 vs 0.650 orders",TEAL)
        stat(d,40,296,400,"Variable margin","-₹12.73","Difference per assigned user",RED)
        stat(d,40,422,400,"Conversion lift","+0.35 pp","No clear lift",PURPLE)
        image_panel(im,d,"experiment","Live dashboard  /  Experiment")
    elif i==7:
        box(d,(40,158,1240,550))
        heading(d,60,170,"ADDITIONAL NIGHT ORDERS PER 1,000 ASSIGNED CUSTOMERS")
        weeks=data["experiment"]["weekly_night_order_frequency_effect"]
        left,right,top,bottom=126,1170,206,497
        xx=lambda i:left+i*(right-left)/7
        yy=lambda v:bottom-(v*1000+10)*(bottom-top)/50
        for tick in [-10,0,10,20,30,40]:
            y=yy(tick/1000)
            d.line((left,y,right,y),fill=MUTED if tick==0 else LINE,width=2 if tick==0 else 1)
            txt(d,(left-12,y),str(tick),15,MUTED,anchor="rm")
        band=[(xx(n),yy(w["ci95_high"])) for n,w in enumerate(weeks)]+[(xx(n),yy(weeks[n]["ci95_low"])) for n in reversed(range(8))]
        d.polygon(band,fill="#443d68")
        pts=[(xx(n),yy(w["difference"])) for n,w in enumerate(weeks)]
        d.line(pts,fill=PURPLE,width=4)
        for n,(x,y) in enumerate(pts):
            d.ellipse((x-5,y-5,x+5,y+5),fill=PURPLE)
            txt(d,(x,510),"W"+str(n+1),15,MUTED,anchor="mt")
    elif i==8:
        box(d,(40,158,420,550))
        heading(d,58,180,"RECONCILIATION")
        txt(d,(58,221),"12 queries",30,INK,"bold")
        txt(d,(58,274),"24 comparisons",27,TEAL,"bold")
        txt(d,(58,330),"PASS",34,PURPLE,"bold")
        paragraph(d,(58,400),"Run the Python validation script after generating SQL and analysis outputs.",17,340,MUTED)
        code_panel(d,"src/validate_results.py","def compare(",8)
    else:
        box(d,(40,158,1240,550))
        heading(d,60,175,"DECISION  /  NEXT EXPERIMENT")
        for n,(title,body) in enumerate([("01  Review costs","Prioritize Hyderabad and Gurugram night operations."),("02  Test a targeted offer","Randomize a fee waiver or minimum basket threshold."),("03  Measure value","Use contribution per assigned customer as the primary outcome.")]):
            y=211+n*105
            box(d,(60,y,1220,y+88))
            txt(d,(80,y+12),title,23,TEAL if n!=1 else PURPLE,"bold")
            txt(d,(80,y+48),body,18,MUTED)
    return im

def caption(base,text,number):
    im=base.copy(); d=ImageDraw.Draw(im)
    d.rectangle((0,566,W,H),fill="#0b2029")
    d.line((40,566,1240,566),fill=LINE,width=1)
    txt(d,(40,576),"AI NARRATION  /  CAPTIONS",12,TEAL,"bold")
    lines=wrap(d,text,25,1170)
    if len(lines)>3: raise ValueError("Caption too long: "+text)
    y=600
    for line in lines:
        txt(d,(40,y),line,25,INK); y+=30
    return im

def read_wav(path):
    with wave.open(str(path),"rb") as f:
        return f.getparams(),f.readframes(f.getnframes())
def write_wav(path,params,frames):
    with wave.open(str(path),"wb") as f:
        f.setparams(params); f.writeframes(frames)
def srt_time(seconds):
    ms=round(seconds*1000)
    h,ms=divmod(ms,3600000); m,ms=divmod(ms,60000); s,ms=divmod(ms,1000)
    return f"{h:02}:{m:02}:{s:02},{ms:03}"
def main():
    if len(sys.argv)<2: raise SystemExit("Supply the Piper ONNX model path.")
    WORK.mkdir(parents=True,exist_ok=True); OUT.mkdir(parents=True,exist_ok=True)
    voice=PiperVoice.load(sys.argv[1])
    ffmpeg=imageio_ffmpeg.get_ffmpeg_exe()
    data=json.loads((ROOT/"reports/exports/analysis_results.json").read_text(encoding="utf-8"))
    import csv
    with (ROOT/"reports/exports/night_margin_by_city.csv").open(encoding="utf-8") as f:
        city=list(csv.DictReader(f))
    params=None; audio=bytearray(); captions=[]; manifest=[]
    for i,scene in enumerate(SCENES):
        files=[WORK/f"scene{i:02}-{j}.wav" for j in range(len(scene["sentences"]))]
        def synth(scale):
            for sentence,path in zip(scene["sentences"],files):
                with wave.open(str(path),"wb") as wav:
                    voice.synthesize_wav(sentence,wav,SynthesisConfig(length_scale=scale))
        reuse=len(sys.argv)>2 and sys.argv[2]=="--reuse-audio" and all(p.exists() for p in files)
        scale=1.12
        if not reuse: synth(scale)
        def duration():
            return sum(read_wav(p)[0].nframes/read_wav(p)[0].framerate for p in files)
        total=duration()
        if not reuse and (total>28.4 or total<25):
            scale=max(.72,min(1.55,scale*26.8/total))
            synth(scale); total=duration()
        if total>28.5:
            tempo=total/28.2
            for path in files:
                tmp=path.with_suffix(".fast.wav")
                subprocess.run([ffmpeg,"-loglevel","error","-y","-i",str(path),"-af",f"atempo={tempo:.6f}",str(tmp)],check=True)
                tmp.replace(path)
            total=duration()
        print(f"Scene {i+1}: speech {total:.2f}s",flush=True)
        base=base_scene(i,scene,data,city)
        # Each scene is exactly thirty seconds, measured in PCM samples.
        scene_audio=bytearray(); local=0.0
        for j,(sentence,path) in enumerate(zip(scene["sentences"],files)):
            p,frames=read_wav(path)
            if params is None: params=p
            assert (p.nchannels,p.sampwidth,p.framerate)==(params.nchannels,params.sampwidth,params.framerate)
            rate=p.framerate; stride=p.nchannels*p.sampwidth
            pause=.45 if j==0 else .25
            scene_audio.extend(b"\0"*(round(pause*rate)*stride))
            local=len(scene_audio)/stride/rate
            start=i*30+local
            scene_audio.extend(frames)
            end=i*30+len(scene_audio)/stride/rate
            captions.append((start,end,sentence))
            img=WORK/f"frame{i:02}-{j}.png"
            caption(base,sentence,j).save(img)
            manifest.append((img,local))
        target=30*params.framerate*params.nchannels*params.sampwidth
        if len(scene_audio)>target: raise ValueError("Scene exceeds 30 seconds")
        scene_audio.extend(b"\0"*(target-len(scene_audio)))
        audio.extend(scene_audio)
    write_wav(WORK/"narration.wav",params,bytes(audio))
    srt="\n\n".join(f"{n}\n{srt_time(a)} --> {srt_time(b)}\n{t}" for n,(a,b,t) in enumerate(captions,1))+"\n"
    (OUT/"Zippto Night Owl.srt").write_text(srt,encoding="utf-8")
    # Keep each caption visible through the pause until the next caption.
    concat=[]
    for n,(path,_) in enumerate(manifest):
        scene_index=n//4; sentence_index=n%4
        start=scene_index*30+manifest[n][1]
        end=scene_index*30+manifest[n+1][1] if sentence_index<3 else (scene_index+1)*30
        if sentence_index==0: start=scene_index*30
        concat.extend(["file '"+path.as_posix()+"'",f"duration {end-start:.6f}"])
    concat.append("file '"+manifest[-1][0].as_posix()+"'")
    (WORK/"frames.txt").write_text("\n".join(concat)+"\n",encoding="utf-8")
    subprocess.run([ffmpeg,"-hide_banner","-loglevel","warning","-y","-f","concat","-safe","0","-i",str(WORK/"frames.txt"),
        "-i",str(WORK/"narration.wav"),"-vf","fps=24,format=yuv420p","-c:v","libx264","-preset","fast","-crf","20",
        "-c:a","aac","-b:a","160k","-t","300","-movflags","+faststart",str(OUT/"Zippto Night Owl Walkthrough.mp4")],check=True)
    print("Video and subtitles written to",OUT)
if __name__=="__main__":
    main()


