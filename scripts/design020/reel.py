"""Render the 19-second storyboard, then a three-second prop slate. Needs FFmpeg with drawtext."""
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse
import json
import subprocess
import wave


def render(root, output):
    def ff(*args):
        subprocess.run(["ffmpeg","-v","error","-nostdin","-filter_complex_threads","2",*args],check=True)
    def still(path):
        return ["-loop","1","-framerate","24","-i",path]

    project=json.loads((root/"boards/crossing.json").read_text(encoding="utf8"))
    if project["fps"]!=24:
        raise ValueError("Use the supplied 24 fps project")
    total=sum(s["frames"] for s in project["shots"])
    pcm=bytearray((total+72)*4000)
    names=["dock-shutters","swell","aperture","swell","dock-shutters"]
    with TemporaryDirectory() as temp:
        temp=Path(temp)
        start=0
        pieces=[]
        def encode(n, *args):
            name=f"part{len(pieces)}.mp4"
            ff(*args,"-an","-frames:v",str(n),"-c:v","libx264","-pix_fmt","yuv420p",
               "-color_range","tv","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",
               "-threads","3","-preset","fast","-crf","17","-video_track_timescale","12288",temp/name)
            pieces.append("file "+name+"\n")
        for i,shot in enumerate(project["shots"]):
            frame=root/f"boards/frame-{i+1:02d}.png"
            n=shot["frames"]
            if i==0:
                encode(n,*still(frame),"-vf","fade=in:0:9,scale=out_range=tv:out_color_matrix=bt709,format=yuv420p,setsar=1")
            else:
                matte=root/f"fx/{names[i-1]}-wide.mp4"
                graph=("[0:v]format=gbrp[a];[1:v]format=gbrp[b];"
                       "[2:v]scale=1280:720:in_range=tv:out_range=full,format=gray,"
                       "tpad=stop_mode=clone:stop_duration=6,split=3[m0][m1][m2];"
                       "[m0][m1][m2]mergeplanes=0x001020:gbrp[m];"
                       "[a][b][m]maskedmerge,setsar=1,scale=out_range=tv:out_color_matrix=bt709,format=yuv420p[out]")
                encode(n,*still(prev),*still(frame),"-i",matte,"-filter_complex",graph,"-map","[out]")
            prev=frame
            with wave.open(str(root/("sounds/"+shot["cue"]+".wav")),"rb") as sound:
                assert sound.getparams()[:3]==(1,2,48000)
                data=sound.readframes(sound.getnframes())
                offset=(start+(15 if i else 3))*4000
                assert offset+len(data)<=(start+n)*4000
                pcm[offset:offset+len(data)]=data
            start+=n
        slate=("scale=810:-2:out_range=tv:out_color_matrix=bt709,format=yuv420p,pad=1280:720:470:(oh-ih)/2:0x102d38,setsar=1,"
               "drawbox=x=0:y=0:w=470:h=720:c=0x102d38:t=fill,"
               "drawtext=text='SIGNAL  HARBOUR':x=44:y=216:fontsize=22:fontcolor=0xedb168,"
               "drawtext=text='The last':x=40:y=270:fontsize=64:fontcolor=white,"
               "drawtext=text='crossing':x=40:y=344:fontsize=64:fontcolor=white,"
               "drawtext=text='Storyboard  /  Sound  /  Props':x=44:y=470:fontsize=22:fontcolor=0xb0d7d4,"
               "fade=out:st=2.6:d=0.4")
        encode(72,*still(root/"models/Harbour-models.jpg"),"-vf",slate)
        with wave.open(str(temp/"track.wav"),"wb") as stream:
            stream.setparams((1,2,48000,0,"NONE","NONE"))
            stream.writeframes(pcm)
        (temp/"parts.txt").write_text("".join(pieces))
        ff("-f","concat","-i",temp/"parts.txt","-i",temp/"track.wav","-c:v","copy",
           "-c:a","aac","-b:a","160k","-movflags","+faststart",output)


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("root",type=Path)
    parser.add_argument("output",type=Path)
    args=parser.parse_args()
    render(args.root,args.output)
