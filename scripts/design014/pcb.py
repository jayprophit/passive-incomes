"""KiCad editable passive voltage-divider board prototype; no external footprint data."""
import csv, json, subprocess, sys
from pathlib import Path
import pcbnew as p
def v(x,y):return p.VECTOR2I(p.FromMM(x),p.FromMM(y))
def build(out):
    out.mkdir(parents=True,exist_ok=True)
    b=p.BOARD();b.SetCopperLayerCount(2)
    nets={}
    for name in ("INPUT","MID","GND"):
        n=p.NETINFO_ITEM(b,name);b.Add(n);nets[name]=n
    def line(start,end,layer,width):
        x=p.PCB_SHAPE(b);x.SetShape(p.SHAPE_T_SEGMENT);x.SetStart(v(*start));x.SetEnd(v(*end));x.SetLayer(layer);x.SetWidth(p.FromMM(width));b.Add(x)
    def txt(label,xy):
        x=p.PCB_TEXT(b);x.SetText(label);x.SetPosition(v(*xy));x.SetTextSize(v(1,1));x.SetTextThickness(p.FromMM(.15));x.SetLayer(p.F_SilkS);b.Add(x)
    def place(ref,value,coords):
        f=p.FOOTPRINT(b);f.SetReference(ref);f.SetValue(value);f.SetPosition(v(*coords[0][0]));f.Reference().SetVisible(False);f.Value().SetVisible(False)
        f.SetAttributes(p.FP_THROUGH_HOLE);b.Add(f)
        for i,(xy,net) in enumerate(coords,1):
            pad=p.PAD(f);pad.SetNumber(str(i));pad.SetAttribute(p.PAD_ATTRIB_PTH);pad.SetShape(p.PAD_SHAPE_CIRCLE);pad.SetSize(v(2.2,2.2));pad.SetDrillSize(v(.9,.9));pad.SetLayerSet(pad.PTHMask());pad.SetPosition(v(*xy));pad.SetNet(nets[net]);f.Add(pad)
        return f
    points={"input":(55,55),"r1a":(60,55),"r1b":(70,55),"r2a":(77,55),"r2b":(87,55),"ground":(92,55),"mid":(73.5,65)}
    place("TP1","INPUT",[(points["input"],"INPUT")])
    place("R1","10k",[(points["r1a"],"INPUT"),(points["r1b"],"MID")])
    place("R2","10k",[(points["r2a"],"MID"),(points["r2b"],"GND")])
    place("TP2","MID",[(points["mid"],"MID")]);place("TP3","GND",[(points["ground"],"GND")])
    def track(a,z,net):
        x=p.PCB_TRACK(b);x.SetStart(v(*a));x.SetEnd(v(*z));x.SetLayer(p.F_Cu);x.SetWidth(p.FromMM(.5));x.SetNet(nets[net]);b.Add(x)
    for a,z,net in [("input","r1a","INPUT"),("r1b","r2a","MID"),("r2b","ground","GND")]:
        track(points[a],points[z],net)
    track((73.5,55),points["mid"],"MID")
    corners=[(50,49),(97,49),(97,70),(50,70)]
    for a,z in zip(corners,corners[1:]+corners[:1]):line(a,z,p.Edge_Cuts,.05)
    for label,xy in [("IN",(55,52)),("R1 10k",(65,52)),("R2 10k",(82,52)),("GND",(92,52)),("MID",(73.5,68)),("FIELD LAB / 5V MAX DEMO",(73.5,61))]:txt(label,xy)
    pcb=out/"field-lab-divider.kicad_pcb";p.SaveBoard(str(pcb),b)
    imported=p.LoadBoard(str(pcb));assert len(list(imported.GetFootprints()))==5 and len(list(imported.GetTracks()))==4
    report=out/"drc.json"
    result=subprocess.run(["kicad-cli","pcb","drc","--format","json","--output",str(report),str(pcb)],capture_output=True,text=True)
    if result.returncode:raise RuntimeError(result.stdout+result.stderr)
    doc=json.loads(report.read_text())
    errors=[x for x in doc.get("violations",[])+doc.get("unconnected_items",[]) if x.get("severity")=="error"]
    assert not errors, errors
    # Original schematic drawing, not a KiCad schematic or formal schematic parity test.
    (out/"schematic.svg").write_text('''<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 900 520"><rect width="900" height="520" fill="#f3f7f5"/><g fill="#18343e" font-family="sans-serif"><text x="40" y="55" font-size="28" font-weight="bold">FIELD LAB / PASSIVE DIVIDER</text><text x="40" y="82" font-size="16">Two equal resistors • disconnected, conceptual low-voltage teaching board</text><g stroke="#18343e" fill="none" stroke-width="3"><path d="M130 170 H235 M365 170 H450 V260 H580 M450 260 V315 M450 405 V434 H720"/><rect x="235" y="155" width="130" height="30"/><rect x="435" y="315" width="30" height="90"/><circle cx="130" cy="170" r="7"/><circle cx="580" cy="260" r="7"/><circle cx="720" cy="434" r="7"/><circle cx="450" cy="260" r="4" fill="#18343e"/></g><g font-size="18"><text x="90" y="145">TP1 IN</text><text x="240" y="142">R1 10 kΩ</text><text x="596" y="266">TP2 MID</text><text x="475" y="365">R2 10 kΩ</text><text x="728" y="438">TP3 GND</text><text x="40" y="475" font-size="15">Ideal unloaded MID = INPUT / 2. No powered circuit, fabrication or safety approval.</text></g></g></svg>''')
    with (out/"bom.csv").open("w",newline="") as f:
        w=csv.writer(f);w.writerow(["reference","value","kind","quantity"]);w.writerows([["R1;R2","10 kOhm","through-hole resistor; verify dimensions",2],["TP1;TP2;TP3","test point","handcrafted plated pad",3]])
    (out/"netlist.json").write_text(json.dumps({"INPUT":["TP1.1","R1.1"],"MID":["R1.2","R2.1","TP2.1"],"GND":["R2.2","TP3.1"]},indent=2)+"\n")
    (out/"qualification.json").write_text(json.dumps({"kicad":p.GetBuildVersion(),"footprints":5,"tracks":4,"drc_errors":len(errors),"drc_warnings":sum(x.get("severity")=="warning" for x in doc.get("violations",[])),"unconnected_items":len(doc.get("unconnected_items",[])),"schematic_parity":"not run; editable SVG conceptual schematic","limits":"Unpowered educational design only; no manufacture or electrical safety verification."},indent=2)+"\n")
    print((out/"qualification.json").read_text())
if __name__=="__main__":build(Path(sys.argv[1]))
