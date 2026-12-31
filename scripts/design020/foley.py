"""Reproducible non-musical mechanical and shoreline one-shots. No sampled recordings."""
from pathlib import Path
import argparse,hashlib,json,math,random,struct,wave

RATE=48000
TAU=math.tau
DURATIONS={"latch":.32,"hawser":.67,"swell":1.12,"winch":.52}


def render(family,take,seed):
    rng=random.Random(seed+31*take+200*list(DURATIONS).index(family))
    n=round(RATE*DURATIONS[family]*(.9+.10*take))
    values=[]
    low=mid=slow=0
    offset=rng.uniform(.025,.055)
    for i in range(n):
        t=i/RATE
        u=i/(n-1)
        noise=rng.uniform(-1,1)
        slow+=.012*(noise-slow)
        low+=.075*(noise-low)
        mid+=.34*(noise-mid)
        if family=="latch":
            v=0
            for delay,weight in ((.006,1),(offset+.043,.65)):
                age=t-delay
                if age>=0:
                    ring=sum(math.sin(TAU*f*(.77+take*.08)*age)*a*math.exp(-age*k)
                             for f,a,k in [(1381,.62,46),(2357,.31,58),(4193,.25,86),(370,.6,130)])
                    v+=weight*(ring+math.exp(-age*290)*noise)
        elif family=="hawser":
            envelope=math.sin(math.pi*u)**1.2
            grain=(.44+.56*abs(math.sin(TAU*((19+take*4)*t+11*t*t))))**3
            v=envelope*grain*(low-slow+.18*(mid-low))+.12*low*math.exp(-t*25)
        elif family=="swell":
            envelope=(1-math.exp(-t*8))*math.exp(-u*2.8)*(1-u**3)
            splash=math.exp(-((u-.31)/.15)**2)
            v=envelope*(slow*2.1+(low-slow)*(.72+.13*take)+.33*(mid-low)*splash)
        else:
            tooth=(t*(12+take*2)-5*t*t)%1
            v=(1-u)**.85*(math.exp(-tooth*12)*(.65*noise+low)+.12*slow)
        values.append(v*min(1,i/85,(n-1-i)/430))
    gain=20500/max(abs(a) for a in values)
    return struct.pack("<%dh"%n,*(round(v*gain) for v in values))


def build(out,seed):
    out.mkdir(parents=True,exist_ok=True)
    entries=[]
    for family in DURATIONS:
        for take in range(1,4):
            name=f"{family}-{take:02d}.wav"
            path=out/name
            if path.exists():
                raise FileExistsError(f"Choose an empty output directory to preserve {name}")
            data=render(family,take,seed)
            with wave.open(str(path),"wb") as f:
                f.setparams((1,2,RATE,0,"NONE","not compressed"))
                f.writeframes(data)
            with wave.open(str(path),"rb") as f:
                assert f.getnchannels()==1 and f.getsampwidth()==2 and f.getframerate()==RATE
                assert f.readframes(f.getnframes())==data
            pcm=struct.unpack("<%dh"%(len(data)//2),data)
            assert pcm[0]==pcm[-1]==0 and max(abs(v) for v in pcm)==20500
            entries.append({"file":name,"frames":len(pcm),"peak_pcm16":20500,
                            "pcm_sha256":hashlib.sha256(data).hexdigest()})
    assert len({x["pcm_sha256"] for x in entries})==12
    (out/"bank.json").write_text(json.dumps({"seed":seed,"sample_rate":RATE,"channels":1,
                                              "bits":16,"sounds":entries},indent=2)+"\n")


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("out",type=Path)
    parser.add_argument("--seed",type=int,default=2719)
    args=parser.parse_args()
    build(args.out,args.seed)
