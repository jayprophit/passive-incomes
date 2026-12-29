"""Original silent motion graphics and non-musical UI sound effects."""
import argparse, json, math, random, struct, subprocess, wave
from pathlib import Path
from PIL import Image, ImageDraw
SAMPLE_RATE=48000
SFX=[("soft-click",.10,520,75,.25),("hard-click",.09,1080,95,.63),("relay-snap",.18,240,45,.80),("panel-pop",.22,360,23,.35),("short-swish",.34,930,9,.87),("air-puff",.40,170,10,.92),("metal-tick",.16,2200,38,.30),("low-impact",.32,85,13,.42)]
def render_sfx(out):
    out.mkdir(parents=True,exist_ok=True);metadata=[]
    for i,(name,seconds,hz,decay,noise) in enumerate(SFX):
        rng=random.Random(276700+i);n=round(SAMPLE_RATE*seconds);frames=[];prev=0
        for k in range(n):
            t=k/SAMPLE_RATE;white=rng.uniform(-1,1);prev=.82*prev+.18*white
            tone=math.sin(2*math.pi*(hz*t+.18*hz*t*t))*math.exp(-decay*t)
            envelope=min(1,t/.003,(seconds-t)/.018)*math.exp(-decay*t/2)
            value=(tone*(1-noise)+(white-prev)*noise)*envelope
            frames.append(value)
        peak=max(abs(x) for x in frames)
        raw=struct.pack("<"+"h"*n,*[round(x/peak*24000) for x in frames])
        p=out/(name+".wav")
        with wave.open(str(p),"wb") as f:f.setparams((1,2,SAMPLE_RATE,0,"NONE","not compressed"));f.writeframes(raw)
        subprocess.run(["ffmpeg","-nostdin","-loglevel","error","-y","-i",str(p),str(p.with_suffix(".flac"))],check=True)
        metadata.append({"id":name,"duration_samples":n,"sample_rate":SAMPLE_RATE,"channels":1,"pcm_peak":24000,"seed":276700+i,"type":"synthetic non-musical sound effect"})
    (out/"sounds.json").write_text(json.dumps(metadata,indent=2)+"\n")
THEMES={"signal-rings":{"background":[12,25,35],"accent":[92,219,175],"secondary":[233,166,87]},"panel-sweep":{"background":[22,29,44],"accent":[112,161,241],"secondary":[238,189,105]}}
def render_motion(out):
    out.mkdir(parents=True,exist_ok=True)
    (out/"themes.json").write_text(json.dumps(THEMES,indent=2)+"\n")
    w,h,fps,seconds=960,540,24,4
    for name,theme in THEMES.items():
        path=out/(name+".mp4")
        cmd=["ffmpeg","-nostdin","-loglevel","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{w}x{h}","-r",str(fps),"-i","-","-an","-c:v","libx264","-threads","2","-preset","fast","-crf","20","-pix_fmt","yuv420p","-movflags","+faststart",str(path)]
        proc=subprocess.Popen(cmd,stdin=subprocess.PIPE)
        for frame in range(fps*seconds):
            phase=2*math.pi*frame/(fps*seconds)
            img=Image.new("RGB",(w,h),tuple(theme["background"]));d=ImageDraw.Draw(img)
            a=tuple(theme["accent"]);b=tuple(theme["secondary"])
            for x in range(0,w,48):d.line((x,0,x,h),fill=(32,47,54),width=1)
            for y in range(0,h,48):d.line((0,y,w,y),fill=(32,47,54),width=1)
            if name=="signal-rings":
                cx,cy=720,260
                for j in range(5):
                    r=52+j*34+9*math.sin(phase+j*.9)
                    d.arc((cx-r,cy-r,cx+r,cy+r),int(frame*3.75+j*40),int(frame*3.75+j*40+245),fill=a if j%2 else b,width=4)
                d.ellipse((cx-12,cy-12,cx+12,cy+12),fill=b)
                d.line((62,360,394,360),fill=a,width=5)
            else:
                for j in range(8):
                    x=630+j*35
                    dy=90*math.sin(phase+j*.65)
                    d.rounded_rectangle((x,170+dy,x+25,370+dy),radius=12,fill=a if j%3 else b)
                d.line((62,360,395+55*math.sin(phase),360),fill=b,width=5)
            # The left half remains a deliberate title-safe space for customer overlays.
            proc.stdin.write(img.tobytes())
        proc.stdin.close()
        if proc.wait():raise RuntimeError("Motion export failed")
        subprocess.run(["ffmpeg","-nostdin","-loglevel","error","-y","-i",str(path),"-an","-c:v","libvpx-vp9","-threads","2","-crf","32","-b:v","0",str(path.with_suffix(".webm"))],check=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("kind",choices=["sfx","motion"]);p.add_argument("output",type=Path);a=p.parse_args();(render_sfx if a.kind=="sfx" else render_motion)(a.output)
