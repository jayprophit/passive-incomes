"""Original parametric modular desktop trays. Run with CadQuery 2.7."""
from pathlib import Path
import argparse, json
import cadquery as cq

VARIANTS = {"square":(40,40,18), "double":(80,40,18), "large":(80,80,24)}
WALL=2.4
FLOOR=2.4
def tray(w,d,h):
    outer=cq.Workplane("XY").box(w,d,h,centered=(True, True, False)).edges("|Z").fillet(3)
    inside=cq.Workplane("XY",origin=(0,0,FLOOR)).box(w-2*WALL,d-2*WALL,h,centered=(True,True,False)).edges("|Z").fillet(1.2)
    return outer.cut(inside)

def drawing(name,w,d,h):
    scale=3
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 840 545">
<rect width="840" height="545" fill="#f5f8fa"/><g font-family="sans-serif" fill="#183449">
<text x="38" y="43" font-size="27" font-weight="bold">FIELDGRID / {name.upper()} TRAY</text>
<text x="38" y="67" font-size="13">Nominal dimensions in mm • revision 1 • not a fabrication qualification</text>
<g transform="translate(80 112)" stroke="#183449" stroke-width="2" fill="none">
<rect width="{w*scale}" height="{d*scale}" rx="9"/><rect x="{WALL*scale}" y="{WALL*scale}" width="{(w-2*WALL)*scale}" height="{(d-2*WALL)*scale}" rx="3.6"/>
<path d="M 0 -14 V -30 M {w*scale} -14 V -30 M 0 -22 H {w*scale} M -14 0 H -34 M -14 {d*scale} H -34 M -26 0 V {d*scale}"/>
<text x="{w*scale/2}" y="-28" fill="#183449" stroke="none" text-anchor="middle">{w}</text>
<text x="-35" y="{d*scale/2}" fill="#183449" stroke="none" text-anchor="end">{d}</text>
<text x="0" y="{d*scale+25}" fill="#183449" stroke="none" font-size="14">TOP VIEW</text>
</g><g transform="translate(400 112)" stroke="#183449" stroke-width="2" fill="none">
<path d="M0 0 H{w*scale} V{h*scale} H0 Z M0 {h*scale-FLOOR*scale} H{w*scale}" />
<path d="M{w*scale+8} 0 H{w*scale+26} M{w*scale+8} {h*scale} H{w*scale+26} M{w*scale+20} 0 V{h*scale}"/>
<text x="{w*scale+32}" y="{h*scale/2}" fill="#183449" stroke="none">{h}</text>
<text x="0" y="{h*scale+25}" fill="#183449" stroke="none" font-size="14">SIDE VIEW</text>
</g><g font-size="16"><text x="400" y="265">Wall: {WALL} mm</text><text x="400" y="293">Floor: {FLOOR} mm</text><text x="400" y="321">Outer corner radius: 3 mm</text><text x="400" y="349">Inner corner radius: 1.2 mm</text>
<text x="38" y="495" font-size="13">Use STEP for editing/interchange; STL for slicer import. Confirm real fit and material before use.</text></g></g></svg>'''
def main(out):
    out.mkdir(parents=True,exist_ok=True)
    data={}
    for name,(w,d,h) in VARIANTS.items():
        part=tray(w,d,h)
        cq.exporters.export(part,str(out/f"{name}.step"))
        cq.exporters.export(part,str(out/f"{name}.stl"),tolerance=0.08,angularTolerance=0.12)
        (out/f"{name}-drawing.svg").write_text(drawing(name,w,d,h),encoding="utf-8")
        imported=cq.importers.importStep(str(out/f"{name}.step"))
        bb=imported.val().BoundingBox()
        assert imported.val().isValid() and len(imported.solids().vals())==1
        assert all(abs(a-b)<0.01 for a,b in zip((bb.xlen,bb.ylen,bb.zlen),(w,d,h)))
        assert abs(imported.val().Volume()-part.val().Volume())<0.01
        data[name]={"size_mm":[w,d,h],"wall_mm":WALL,"floor_mm":FLOOR,"step_import_valid":True,"volume_mm3":round(part.val().Volume(),3)}
    (out/"dimensions.json").write_text(json.dumps(data,indent=2)+"\n")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("output",type=Path);main(p.parse_args().output)
