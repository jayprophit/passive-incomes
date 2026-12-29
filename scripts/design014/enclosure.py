"""Original two-part electronics mock-up enclosures. CadQuery 2.7."""
from pathlib import Path
import argparse,json,math
import cadquery as cq
VARIANTS={"compact":(70,50,22),"wide":(100,65,26)}
WALL=2.5; FLOOR=2.5; LID=2.5; CLEARANCE=.5; LIP=3.0
def make(w,d,h):
    # Non-load-bearing, loose removable locating lid; no snap, seal or electrical safety claim.
    body=cq.Workplane("XY").box(w,d,h,centered=(True,True,False)).edges("|Z").fillet(3)
    cavity=cq.Workplane("XY",origin=(0,0,FLOOR)).box(w-2*WALL,d-2*WALL,h,centered=(True,True,False)).edges("|Z").fillet(1)
    body=body.cut(cavity)
    # Open slot for dummy cable; no sharp live electrical use.
    body=body.cut(cq.Workplane("XY",origin=(0,-d/2,h-6)).box(12,6,8,centered=(True,True,False)))
    lid=cq.Workplane("XY").box(w,d,LID,centered=(True,True,False)).edges("|Z").fillet(3)
    locating_outer=cq.Workplane("XY",origin=(0,0,-LIP)).box(w-2*WALL-2*CLEARANCE,d-2*WALL-2*CLEARANCE,LIP,centered=(True,True,False)).edges("|Z").fillet(1)
    locating_inner=cq.Workplane("XY",origin=(0,0,-LIP-.1)).box(w-2*WALL-2*CLEARANCE-3,d-2*WALL-2*CLEARANCE-3,LIP+.2,centered=(True,True,False)).edges("|Z").fillet(.6)
    lid=lid.union(locating_outer.cut(locating_inner))
    return body,lid
def drawing(name,w,d,h):
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 600"><rect width="900" height="600" fill="#f2f6f4"/><g font-family="sans-serif" fill="#19313b"><text x="36" y="47" font-size="25" font-weight="bold">FIELD CASE — {name.upper()}</text><text x="36" y="76" font-size="15">Nominal dimensions in mm • design mock-up</text>
<g transform="translate(100 130)" fill="none" stroke="#19313b" stroke-width="2"><rect width="{w*3}" height="{d*3}" rx="9"/><rect x="7.5" y="7.5" width="{(w-5)*3}" height="{(d-5)*3}" rx="3"/><path d="M0 -12 V-30 M{w*3} -12 V-30 M0 -22 H{w*3} M-10 0 H-30 M-10 {d*3} H-30 M-21 0 V{d*3}"/><text x="{w*1.5}" y="-27" text-anchor="middle" fill="#19313b" stroke="none">{w}</text><text x="-35" y="{d*1.5}" text-anchor="end" fill="#19313b" stroke="none">{d}</text><text x="0" y="{d*3+28}" fill="#19313b" stroke="none">TOP / BODY</text></g>
<g transform="translate(490 130)" stroke="#19313b" stroke-width="2" fill="none"><rect width="{w*3}" height="{h*3}" rx="2"/><path d="M0 {h*3-7.5} H{w*3} M{w*1.5-18} 0 V18 H{w*1.5+18} V0"/><text x="0" y="{h*3+28}" fill="#19313b" stroke="none">SIDE / BODY ({h} mm)</text></g>
<g font-size="17"><text x="490" y="295">Wall/floor: 2.5 mm</text><text x="490" y="327">Lid top: 2.5 mm</text><text x="490" y="359">Locating lip: 3.0 mm</text><text x="490" y="391">Nominal clearance: 0.5 mm / side</text><text x="490" y="423">Open cable notch: 12 mm</text><text x="36" y="550" font-size="15">Dry-fit only. No printer, ingress, fire, electrical, thermal or physical qualification.</text></g></g></svg>'''
def build(out):
    out.mkdir(parents=True,exist_ok=True);records={}
    for name,(w,d,h) in VARIANTS.items():
        body,lid=make(w,d,h)
        # In CAD the locating lip fits without intersecting the body at closed position.
        positioned=lid.translate((0,0,h));overlap=body.intersect(positioned).val().Volume()
        assert abs(overlap)<1e-5, overlap
        sizes={}
        for label,shape,expected in [("body",body,(w,d,h)),("lid",lid,(w,d,LID+LIP))]:
            stem=f"{name}-{label}";step=out/(stem+".step");stl=out/(stem+".stl")
            cq.exporters.export(shape,str(step));cq.exporters.export(shape,str(stl),tolerance=.07,angularTolerance=.12)
            part=cq.importers.importStep(str(step));bb=part.val().BoundingBox()
            assert part.val().isValid() and len(part.solids().vals())==1
            assert all(abs(a-b)<.02 for a,b in zip((bb.xlen,bb.ylen,bb.zlen),expected))
            assert abs(part.val().Volume()-shape.val().Volume())<.02
            sizes[label]={"bounds_mm":list(expected),"solid_volume_mm3":round(part.val().Volume(),4)}
        (out/f"{name}-drawing.svg").write_text(drawing(name,w,d,h))
        records[name]={"parts":sizes,"cad_overlap_mm3":round(overlap,6),"nominal_clearance_per_side_mm":CLEARANCE}
    (out/"dimensions.json").write_text(json.dumps(records,indent=2)+"\n")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("output",type=Path);build(p.parse_args().output)
