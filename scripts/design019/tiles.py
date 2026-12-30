"""Original flat decorative cut profiles. Neutral millimetre DXF and SVG; no kerf compensation."""
from pathlib import Path
import math,json,sys,subprocess
import ezdxf
from ezdxf import units
from PIL import Image
import cadquery as cq

def rect(x,y,w,h):return [(x,y),(x+w,y),(x+w,y+h),(x,y+h)]
def hexagon(x,y,r):return [(round(x+r*math.cos(i*math.pi/3),5),round(y+r*math.sin(i*math.pi/3),5)) for i in range(6)]
def area(p):return abs(sum(a[0]*b[1]-a[1]*b[0] for a,b in zip(p,p[1:]+p[:1])))/2
def bbox(p):return min(x for x,y in p),min(y for x,y in p),max(x for x,y in p),max(y for x,y in p)
def gap(a,b):
    return math.hypot(max(a[0]-b[2],b[0]-a[2],0),max(a[1]-b[3],b[1]-a[3],0))
def make(out):
    out.mkdir(parents=True,exist_ok=True)
    designs={
        "window-grid":(100,100,[rect(x,y,19,19) for x in (12,40.5,69) for y in (12,40.5,69)]),
        "hex-grid":(120,100,[hexagon(x,y,10) for x in (18,46,74,102) for y in (17,50,83)]),
        "ribbon-slots":(140,100,[rect(10+i*22,13+(i%2)*15,12,59) for i in range(6)]),
    }
    records={}
    for name,(w,h,holes) in designs.items():
        paths=[rect(0,0,w,h),*holes]
        boxes=[bbox(p) for p in holes]
        margin=min(min(x,y,w-u,h-v) for x,y,u,v in boxes)
        min_gap=min(gap(a,b) for i,a in enumerate(boxes) for b in boxes[i+1:])
        assert margin>=8 and min_gap>=7,(name,margin,min_gap)
        d=ezdxf.new("R2010");d.units=units.MM;d.layers.new("CUT",dxfattribs={"color":1})
        for points in paths:d.modelspace().add_lwpolyline(points,format="xy",close=True,dxfattribs={"layer":"CUT"})
        file=out/(name+".dxf");d.saveas(file)
        imported=ezdxf.readfile(file);assert imported.units==units.MM and not imported.audit().errors
        ents=list(imported.modelspace());assert len(ents)==len(paths) and all(e.dxftype()=="LWPOLYLINE" and e.closed and e.dxf.layer=="CUT" for e in ents)
        for p,e in zip(paths,ents):assert all(math.dist(a,b)<1e-6 for a,b in zip(p,e.get_points("xy")))
        # Native CadQuery DXF import and planar extrusion; compare net area and solid volume.
        work=cq.importers.importDXF(str(file));solid=work.wires().toPending().extrude(2)
        expected=w*h-sum(area(p) for p in holes)
        actual=sum(s.Volume() for s in solid.solids().vals())
        assert abs(actual-expected*2)<.1 and all(s.isValid() for s in solid.solids().vals()),(name,expected,actual)
        def polygon(p):return "M"+" L".join(f"{x:.5f},{h-y:.5f}" for x,y in p)+" Z"
        data=" ".join(polygon(p) for p in paths)
        svg=f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}"><path d="{data}" fill="none" stroke="#ff0000" stroke-width="0.1"/></svg>'
        (out/(name+".svg")).write_text(svg)
        # Distinct preview, not the cutting file.
        preview=out/(name+"-preview.svg");preview.write_text(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 {w} {h}"><rect width="{w}" height="{h}" fill="#eee7d8"/><path d="{data}" fill="#375c57" fill-rule="evenodd"/></svg>')
        png=out/(name+"-preview.png");subprocess.run(["inkscape",str(preview),"--export-width=560",f"--export-filename={png}"],check=True,capture_output=True)
        with Image.open(png) as im:im.load();assert im.width==560
        preview.unlink()
        records[name]={"width_mm":w,"height_mm":h,"cutouts":len(holes),"closed_cut_paths":len(paths),"bounding_box_min_gap_mm":round(min_gap,3),"min_border_mm":margin,"net_area_mm2":round(expected,3),"native_extrusion_volume_mm3":round(actual,3),"native_dxf_import":True}
    (out/"dimensions.json").write_text(json.dumps(records,indent=2)+"\n")
if __name__=="__main__":make(Path(sys.argv[1]))
