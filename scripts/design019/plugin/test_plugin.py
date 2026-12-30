"""Actual compiled LV2 binary through descriptor and a native FFmpeg LV2 host."""
from pathlib import Path
import ctypes as C,math,sys,subprocess,struct,os,json
BUNDLE=Path(sys.argv[1]).resolve()
class Descriptor(C.Structure):pass
Ptr=C.POINTER(Descriptor);H=C.c_void_p
Create=C.CFUNCTYPE(H,Ptr,C.c_double,C.c_char_p,H)
Connect=C.CFUNCTYPE(None,H,C.c_uint32,H);Run=C.CFUNCTYPE(None,H,C.c_uint32);Cleanup=C.CFUNCTYPE(None,H)
Descriptor._fields_=[("uri",C.c_char_p),("create",Create),("connect",Connect),("activate",H),("run",Run),("deactivate",H),("cleanup",Cleanup),("extension",H)]
dll=C.CDLL(str(BUNDLE/"contour.so"));dll.lv2_descriptor.restype=Ptr;dll.lv2_descriptor.argtypes=[C.c_uint32]
d=dll.lv2_descriptor(0);assert d.contents.uri==b"urn:fieldlab:contour:1" and not dll.lv2_descriptor(1)
inst=d.contents.create(d,48000,b"",None);assert inst
a=(C.c_float*6)(-.8,-.4,0,.2,.7,float("nan"));b=(C.c_float*6)(.1,-.3,.4,.5,-.8,.6);x=(C.c_float*6)();y=(C.c_float*6)();drive=C.c_float(4);mix=C.c_float(0);level=C.c_float(1)
try:
    for i,p in enumerate([a,b,x,y,drive,mix,level]):d.contents.connect(inst,i,C.addressof(p))
    d.contents.run(inst,6);assert list(x)[:5]==list(a)[:5] and x[5]==0 and list(y)==list(b)
    mix.value=1;d.contents.run(inst,6)
    for inp,out in ((a,x),(b,y)):
        for p,q in zip(inp,out):assert abs(q-(math.tanh(p*4)/math.tanh(4) if math.isfinite(p) else 0))<2e-6
    assert x[5]==0;level.value=0;d.contents.run(inst,6);assert list(x)==[0]*6 and list(y)==[0]*6
finally:d.contents.cleanup(inst)
env={**os.environ,"LV2_PATH":str(BUNDLE.parent)}
base=["ffmpeg","-v","error","-nostdin","-f","lavfi","-i","aevalsrc=0.15*sin(2*PI*440*t)|0.25*sin(2*PI*700*t):s=48000:d=0.2"]
def host(filtered):
    cmd=base+(["-af","lv2=plugin=urn\\\\:fieldlab\\\\:contour\\\\:1"] if filtered else [])+["-f","f32le","-acodec","pcm_f32le","-ar","48000","-ac","2","-"]
    b=subprocess.check_output(cmd,env=env,stderr=subprocess.PIPE,timeout=20);return struct.unpack("<"+"f"*(len(b)//4),b)
plain=host(False);wet=host(True)
assert len(plain)==len(wet)==19200
expected=lambda x:.8*(.25*x+.75*math.tanh(3*x)/math.tanh(3))
err=max(abs(expected(x)-y) for x,y in zip(plain,wet));assert err<3e-6 and max(abs(x-y) for x,y in zip(plain,wet))>.05
print(json.dumps({"descriptor":"PASS","ports":7,"dry_bypass":True,"wet_formula":True,"NaN_sanitized":True,"zero_level":True,"native_ffmpeg_lv2_host":"PASS","sample_rate":48000,"stereo_frames":9600,"max_native_sample_error":err}))
