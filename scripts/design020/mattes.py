"""Generate 24 fps black-to-white luma transition masks for two aspect ratios."""
import json,sys,subprocess
from pathlib import Path
import numpy as np

def decode(path,w,h):
    data=subprocess.check_output(["ffmpeg","-nostdin","-v","error","-i",str(path),
        "-pix_fmt","gray","-f","rawvideo","-"],timeout=50)
    return np.frombuffer(data,dtype=np.uint8).reshape((-1,h,w))


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    checks={}
    for ratio,w,h in [("wide",960,540),("vertical",540,960)]:
        x=np.linspace(0,1,w,dtype="f")[None,:]
        y=np.linspace(0,1,h,dtype="f")[:,None]
        fields={"swell":1-y+.06*np.sin(x*13+.4)+.012*np.sin(x*28),
                "aperture":np.sqrt(((x-.5)*w/h)**2+(y-.5)**2),
                "dock-shutters":.56*x+.18*y+.26*((x*8)%1)}
        for label,field in fields.items():
            path=out/(label+"-"+ratio+".mp4")
            f=(field-field.min())/(field.max()-field.min())
            command=["ffmpeg","-nostdin","-v","error","-y","-f","rawvideo","-pixel_format","gray",
                     "-video_size",f"{w}x{h}","-framerate","24","-i","pipe:0","-vf","scale=iw*2:ih*2:flags=bicubic",
                     "-c:v","libx264","-pix_fmt","yuv420p","-crf","14","-threads","3","-movflags","+faststart",str(path)]
            with subprocess.Popen(command,stdin=subprocess.PIPE) as job:
                for i in range(30):
                    t=i/29
                    frame=np.clip((t*t*(3-2*t)*1.08-.04-f)*20+.5,0,1)
                    job.stdin.write(np.round(frame*255).astype("uint8").tobytes())
                job.stdin.close()
                assert job.wait(timeout=90)==0
            meta=json.loads(subprocess.check_output(["ffprobe","-v","error","-show_entries",
                    "stream=codec_type,codec_name,width,height,r_frame_rate,nb_frames","-of","json",str(path)]))["streams"]
            stream,=meta
            assert (stream["width"],stream["height"],stream["codec_name"],stream["r_frame_rate"])==(w*2,h*2,"h264","24/1")
            frames=decode(path,2*w,2*h)
            brightness=frames.mean(axis=(1,2))
            assert len(frames)==30 and frames[0].max()<3 and frames[-1].min()>252
            assert np.min(np.diff(brightness))>=-.05 and 5<brightness[14]<249
            checks[path.name]={"width":w*2,"height":h*2,"frames":len(frames),"fps":24,
                "first_mid_last_mean":[round(float(brightness[i]),3) for i in [0,14,29]],"silent":True}
    (out/"mattes.json").write_text(json.dumps(checks,indent=2)+"\n")


if __name__=="__main__":
    build(Path(sys.argv[1]))
