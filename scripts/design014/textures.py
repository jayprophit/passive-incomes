"""Original periodic material textures; base colour, roughness, tangent-space normal."""
import argparse,json,math
from pathlib import Path
import numpy as np
from PIL import Image
SIZE=320
MATERIALS={
 "kiln-ochre":{"base":[166,105,66],"rough":.78,"scale":.55,"mode":"ceramic"},
 "river-slate":{"base":[81,103,112],"rough":.66,"scale":.48,"mode":"stone"},
 "brushed-copper":{"base":[165,102,66],"rough":.37,"scale":.21,"mode":"metal"}
}
def noise(x,y,seed,mode):
    rng=np.random.default_rng(seed);a=np.zeros_like(x,dtype=float)
    if mode=="metal":
        # Periodic long brush strokes aligned along x, mixed with low-frequency oxidation.
        for _ in range(24):
            kx=int(rng.integers(0,3));ky=int(rng.integers(5,44))
            a+=rng.uniform(.02,.18)*np.sin(kx*x+ky*y+rng.uniform(0,2*np.pi))
    else:
        for band,amp in [(3,.45),(7,.22),(18,.12),(36,.06)]:
            for _ in range(5):
                kx=int(rng.integers(1,band+1));ky=int(rng.integers(-band,band+1))
                a+=amp/5*np.cos(kx*x+ky*y+rng.uniform(0,2*np.pi))
        if mode=="stone":a+=.24*np.sin(3*x+2*y+.55*np.sin(y*4))
    return np.tanh(a*2)
def build(out):
    out.mkdir(parents=True,exist_ok=True);a=np.arange(SIZE)*2*np.pi/SIZE;x,y=np.meshgrid(a,a);records={}
    for i,(name,s) in enumerate(MATERIALS.items()):
        h=noise(x,y,14041+i,s["mode"])
        # Evaluate the procedural function after a full tile period as a separate periodicity check.
        err=float(max(np.max(np.abs(h-noise(x+2*np.pi,y,14041+i,s["mode"]))),np.max(np.abs(h-noise(x,y+2*np.pi,14041+i,s["mode"])))))
        assert err<1e-10
        c=np.clip(np.asarray(s["base"])[None,None,:]+h[:,:,None]*np.array([32,27,22]),0,255).astype(np.uint8)
        rough=np.clip((s["rough"]+h*.1)*255,0,255).astype(np.uint8)
        dx=(np.roll(h,-1,axis=1)-np.roll(h,1,axis=1))*s["scale"]*2
        dy=(np.roll(h,-1,axis=0)-np.roll(h,1,axis=0))*s["scale"]*2
        n=np.stack((-dx,dy,np.ones_like(h)),axis=2);n/=np.linalg.norm(n,axis=2,keepdims=True)
        normal=np.clip((n*.5+.5)*255,0,255).astype(np.uint8)
        metallic=np.full((SIZE,SIZE),245 if s["mode"]=="metal" else 0,dtype=np.uint8)
        for suffix,arr in [("basecolor",c),("roughness",rough),("normal",normal),("metalness",metallic)]:
            Image.fromarray(arr).save(out/f"{name}-{suffix}.png")
        records[name]={"size":[SIZE,SIZE],"periodic_error":err,"maps":["basecolor","roughness","normal","metalness"],"basecolor_space":"sRGB","other_maps":"linear data","normal":"OpenGL +Y","design":"original procedural approximation, not a calibrated measured material"}
    (out/"materials.json").write_text(json.dumps(records,indent=2)+"\n")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("output",type=Path);build(p.parse_args().output)
