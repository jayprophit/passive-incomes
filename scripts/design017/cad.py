"""Original concept geometries. CadQuery 2.7; no fabrication or safety approval."""
import argparse,json,math
from pathlib import Path
import cadquery as cq

def robotics(w,d):
    # Unpowered modelling plate and L-shaped accessory bracket: no moving parts.
    base=cq.Workplane("XY").box(w,d,4,centered=(True,True,False)).edges("|Z").fillet(3)
    corners=[(sx*(w/2-9),sy*(d/2-9)) for sx in (-1,1) for sy in (-1,1)]
    original=base.val().Volume()
    base=base.cut(cq.Workplane("XY").pushPoints(corners+[(-12,0),(12,0)]).circle(2).extrude(4))
    assert abs(original-base.val().Volume()-6*math.pi*2**2*4)<.05
    bracket=cq.Workplane("XY").box(32,26,4,centered=(True,True,False)).union(
        cq.Workplane("XY",origin=(0,11,4)).box(32,4,20,centered=(True,True,False)))
    original=bracket.val().Volume()
    bracket=bracket.cut(cq.Workplane("XY").pushPoints([(-9,-4),(9,-4)]).circle(1.75).extrude(4))
    assert abs(original-bracket.val().Volume()-2*math.pi*1.75**2*4)<.05
    return {"base":(base,[w,d,4]),"bracket":(bracket,[32,26,24])}

def nursery(w,d):
    # Two nested open-top trays with drain apertures and generous designed clearance.
    reservoir=cq.Workplane("XY").box(w,d,24,centered=(True,True,False)).edges("|Z").fillet(4)
    cavity=cq.Workplane("XY",origin=(0,0,3)).box(w-6,d-6,30,centered=(True,True,False)).edges("|Z").fillet(2)
    reservoir=reservoir.cut(cavity)
    insert=cq.Workplane("XY").box(w-8,d-8,17,centered=(True,True,False)).edges("|Z").fillet(2)
    insert=insert.cut(cq.Workplane("XY",origin=(0,0,3)).box(w-14,d-14,20,centered=(True,True,False)).edges("|Z").fillet(1))
    holes=[(sx*(w-18)/4,sy*(d-18)/4) for sx in (-1,1) for sy in (-1,1)]
    original=insert.val().Volume()
    insert=insert.cut(cq.Workplane("XY").pushPoints(holes).circle(2.5).extrude(3))
    assert abs(original-insert.val().Volume()-4*math.pi*2.5**2*3)<.05
    # Not a sealed physical device. Insertion clearance checked at floor +3.
    assembly_overlap=reservoir.intersect(insert.translate((0,0,3))).val().Volume()
    assert abs(assembly_overlap)<1e-5,assembly_overlap
    return {"reservoir":(reservoir,[w,d,24]),"insert":(insert,[w-8,d-8,17])}

def svg(name,kind,w,d,parts):
    labels="".join(f'<text x="500" y="{155+i*44}" font-size="17">{p}: {" × ".join(map(str,bounds))} mm</text>' for i,(p,(_,bounds)) in enumerate(parts.items()))
    x=80;y=130;scale=3
    return f'''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 480"><rect width="900" height="480" fill="#f4f7f2"/><g font-family="sans-serif" fill="#193f35"><text x="42" y="48" font-weight="bold" font-size="28">{kind.upper()} / {name.upper()}</text><text x="42" y="76" font-size="15">Nominal millimetres • conceptual component footprint</text><rect x="{x}" y="{y}" width="{w*scale}" height="{d*scale}" rx="12" stroke="#193f35" stroke-width="2" fill="none"/><path d="M{x} {y-20} H{x+w*scale} M{x} {y-30} V{y-10} M{x+w*scale} {y-30} V{y-10}" stroke="#193f35" fill="none"/><text x="{x+w*scale/2}" y="{y-25}" text-anchor="middle">{w}</text><path d="M{x-20} {y} V{y+d*scale} M{x-30} {y} H{x-10} M{x-30} {y+d*scale} H{x-10}" stroke="#193f35"/><text x="{x-38}" y="{y+d*scale/2}" text-anchor="middle">{d}</text>{labels}<text x="42" y="450" font-size="14">Design study only. No physical fit, material or performance qualification.</text></g></svg>'''

def run(kind,out):
    out.mkdir(parents=True,exist_ok=True)
    choices={"compact":(80,54),"extended":(120,78)}
    if kind=="nursery":choices={"desk":(78,58),"window":(120,78)}
    records={}
    for name,(w,d) in choices.items():
        parts=(robotics if kind=="robotics" else nursery)(w,d)
        info={}
        for label,(shape,expected) in parts.items():
            stem=f"{name}-{label}"
            step=out/(stem+".step");stl=out/(stem+".stl")
            cq.exporters.export(shape,str(step));cq.exporters.export(shape,str(stl),tolerance=.07,angularTolerance=.12)
            actual=cq.importers.importStep(str(step));v=actual.val();bb=v.BoundingBox()
            assert len(actual.solids().vals())==1 and v.isValid() and v.Volume()>0
            assert all(abs(a-b)<.02 for a,b in zip((bb.xlen,bb.ylen,bb.zlen),expected)),(stem,bb,expected)
            assert abs(v.Volume()-shape.val().Volume())<.02
            info[label]={"bounds_mm":expected,"volume_mm3":round(v.Volume(),4),"native_step_reimport":True}
        (out/(name+"-drawing.svg")).write_text(svg(name,kind,w,d,parts))
        records[name]={"parts":info,"scope":"unpowered concept / native CAD export; not manufactured"}
        if kind=="nursery":
            records[name].update(nominal_overlap_mm3=0,nominal_side_clearance_mm=1,drain_holes=4,drain_diameter_mm=5)
        else:
            records[name].update(base_holes=6,base_hole_diameter_mm=4,bracket_holes=2,bracket_hole_diameter_mm=3.5)
    (out/"dimensions.json").write_text(json.dumps(records,indent=2)+"\n")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("kind",choices=["robotics","nursery"]);p.add_argument("out",type=Path);a=p.parse_args();run(a.kind,a.out)
