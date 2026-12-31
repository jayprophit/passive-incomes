"""Millimetre-scale original harbour miniatures. Export single-solid CAD and coloured game assets."""
import math
import json
import sys
from pathlib import Path

import cadquery as cq
from scale_glb import scale_file

PAINT = {
    "iron": (0.055,0.13,0.16), "cream": (0.97,0.85,0.62), "red": (0.86,0.21,0.095),
    "brass": (0.94,0.58,0.16), "sea": (0.085,0.42,0.42), "lamp": (1.0,0.8,0.28),
}


def cylinder(r, z, height, x=0, y=0):
    return cq.Workplane("XY",origin=(x,y,z)).circle(r).extrude(height)


def taper(r1, r2, z, height):
    return (cq.Workplane("XY",origin=(0,0,z)).circle(r1).workplane(offset=height)
            .circle(r2).loft(ruled=True))


def lighthouse():
    pieces = [("iron",cylinder(20,0,4)), ("cream",taper(16,14,4,18)),
              ("red",taper(14,12,22,18)), ("cream",taper(12,10,40,18)),
              ("iron",cylinder(15,58,3)), ("brass",cylinder(10,61,1.5)),
              ("lamp",cylinder(8.5,62.5,10)), ("iron",cylinder(11,72.5,2)),
              ("red",taper(12,2,74.5,7)), ("iron",cylinder(1.5,81.5,4))]
    for i in range(6):
        a=i*math.pi/3
        pieces.append(("iron",cylinder(.6,62.5,10,9.2*math.cos(a),9.2*math.sin(a))))
    return pieces


def buoy():
    return [("iron",cylinder(12,0,3)), ("red",taper(12,17,3,7)),
            ("cream",cylinder(17,10,6)), ("red",taper(17,8,16,14)),
            ("iron",cylinder(7,30,3)), ("sea",cylinder(3.5,33,12)),
            ("brass",cylinder(5,45,2)), ("lamp",cylinder(3.4,47,5)),
            ("iron",cylinder(4,52,1))]


def mooring():
    plate=cq.Workplane("XY").box(54,28,5,centered=(True,True,False)).edges("|Z").fillet(3)
    parts=[("iron",plate)]
    for x in (-13,13):
        parts += [("sea",cylinder(9,5,3,x)),("iron",cylinder(6.5,8,16,x)),
                  ("cream",cylinder(9,24,3,x)),("iron",cylinder(7,27,1,x))]
    for x in (-22,22):
        for y in (-9,9):
            parts.append(("brass",cq.Workplane("XY",origin=(x,y,5)).polygon(6,4).extrude(2)))
    return parts


def reel():
    parts=[("sea",cylinder(20,0,3)),("iron",cylinder(11,3,21)),("sea",cylinder(20,24,3)),
           ("brass",cylinder(8,27,2))]
    for i in range(7):
        ring=cylinder(16,3+i*3,3).edges("%CIRCLE").fillet(.65).cut(cylinder(11,3+i*3,3))
        parts.append(("cream",ring))
    hole=cylinder(4,-1,31)
    return [(paint,shape.cut(hole)) for paint,shape in parts]


def make(out):
    out.mkdir(parents=True,exist_ok=True)
    report={}
    for name,builder,extent in [
        ("breakwater-light",lighthouse,(40,40,85.5)),("channel-marker",buoy,(34,34,53)),
        ("twin-bitts",mooring,(54,28,28)),("line-reel",reel,(40,40,29))]:
        assembly=cq.Assembly(name=name)
        merged=None
        pieces=builder()
        for i,(paint,shape) in enumerate(pieces):
            assembly.add(shape, name=f"{paint}-{i:02d}",color=cq.Color(*PAINT[paint]))
            merged = shape if merged is None else merged.union(shape,clean=False)
        assert len(merged.solids().vals())==1 and merged.val().isValid(),name
        stp=out/(name+".step")
        cq.exporters.export(merged,str(stp))
        cq.exporters.export(merged,str(out/(name+".stl")),tolerance=.08,angularTolerance=.18)
        assembly.export(str(out/(name+".glb")),tolerance=.08,angularTolerance=.18)
        scale_file(out/(name+".glb"))
        original=merged.val().Volume()
        step=cq.importers.importStep(str(stp))
        box=step.val().BoundingBox()
        assert len(step.solids().vals())==1 and step.val().isValid() and abs(original-step.val().Volume())<.01
        assert all(abs(a-b)<.01 for a,b in zip((box.xlen,box.ylen,box.zlen),extent))
        report[name]={"bounds_mm":extent,"volume_mm3":round(original,4),"step_solid_count":1,
                      "coloured_parts":len(pieces),"cadquery_reimport":True}
        print(name,report[name],flush=True)
    (out/"dimensions.json").write_text(json.dumps(report,indent=2)+"\n")


if __name__=="__main__":
    make(Path(sys.argv[1]))
