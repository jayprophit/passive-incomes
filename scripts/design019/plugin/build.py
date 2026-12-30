"""Compile the original LV2 effect for Linux. Use an LV2-capable host with the bundle directory."""
from pathlib import Path
import subprocess,sys,shutil,platform
if __name__=="__main__":
    if platform.system()!="Linux":raise SystemExit("This build recipe is qualified on Linux only")
    src=Path(__file__).resolve().parent;out=Path(sys.argv[1]).resolve()/"FieldContour.lv2";out.mkdir(parents=True,exist_ok=True)
    subprocess.run(["cc","-Wall","-Wextra","-Werror","-std=c11","-O2","-fPIC","-shared","-o",str(out/"contour.so"),str(src/"contour.c"),"-lm"],check=True)
    for n in ("manifest.ttl","contour.ttl"):shutil.copyfile(src/n,out/n)
    print(out)
