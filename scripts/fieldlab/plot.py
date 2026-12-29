"""Original flat profiles. Internal units are millimetres, measured from top left."""
from xml.etree import ElementTree as ET

PROFILES = {
    "stake": (26, 130, [(0,4),(4,0),(22,0),(26,4),(26,103),(14,130),(12,130),(0,103)], []),
    "paddle": (44, 86, [(0,4),(4,0),(40,0),(44,4),(44,32),(40,36),(28,36),(28,72),
                        (23,86),(21,86),(16,72),(16,36),(4,36),(0,32)], []),
    "tag": (90, 34, [(0,10),(10,0),(86,0),(90,4),(90,30),(86,34),(10,34),(0,24)], [(11,17,3)]),
}
SHEET = [("stake", 8,9), ("stake",40,9), ("stake",72,9),
         ("paddle",107,9), ("paddle",155,9), ("tag",108,104)]
NAMES = ["Basil","Dill","Rocket","Peas","Mint","Tomatoes"]
# Centre of inscription, angle, maximum length and type size in mm.
TEXT = {"stake": (13,52,-90,85,9), "paddle": (22,18,0,36,7), "tag": (52,17,0,63,9)}


def geometry(name):
    sheet = name == "sheet"
    w, h = (210,148) if sheet else PROFILES[name][:2]
    pieces = SHEET if sheet else [(name,0,0)]
    paths, circles, labels = [], [], []
    for key, x, y in pieces:
        _, _, xy, holes = PROFILES[key]
        paths.append([(x+u, y+v) for u,v in xy])
        circles.extend((x+u,y+v,r) for u,v,r in holes)
        u,v,*style = TEXT[key]
        labels.append([x+u,y+v,*style])
    return w, h, paths, circles, labels


def svg(name):
    w,h,paths,holes,_ = geometry(name)
    s = ET.Element("svg", xmlns="http://www.w3.org/2000/svg", width=f"{w}mm",
                   height=f"{h}mm", viewBox=f"0 0 {w} {h}")
    ET.SubElement(s,"title").text = "Plotmarks / "+name+" / nominal millimetres"
    for group in ("HOLES","OUTLINE"):
        g = ET.SubElement(s,"g",id=group,fill="none",stroke="#102f2c")
        g.set("stroke-width","0.1")
        if group == "HOLES":
            for x,y,r in holes:
                ET.SubElement(g,"circle",cx=str(x),cy=str(y),r=str(r))
        else:
            for pts in paths:
                ET.SubElement(g,"polygon",points=" ".join(f"{x},{y}" for x,y in pts))
    return ET.tostring(s, encoding="utf-8",xml_declaration=True)


def dxf(name):
    # Minimal text DXF. The local drawing origin is the bottom-left instead of top-left.
    w,h,paths,holes,_ = geometry(name)
    tokens = []
    def put(*pairs):
        tokens.extend(str(item) for item in pairs)
    put(0,"SECTION",2,"HEADER",9,"$ACADVER",1,"AC1015",9,"$INSUNITS",70,4,
        9,"$MEASUREMENT",70,1,9,"$EXTMIN",10,0,20,0,30,0,9,"$EXTMAX",10,w,20,h,30,0,0,"ENDSEC")
    put(0,"SECTION",2,"TABLES",0,"TABLE",2,"LAYER",5,"10",330,0,100,"AcDbSymbolTable",70,3)
    for layer, colour in [("0",7),("HOLES",1),("OUTLINE",7)]:
        put(0,"LAYER",5,{"0":"11","HOLES":"12","OUTLINE":"13"}[layer],330,"10",100,"AcDbSymbolTableRecord",100,"AcDbLayerTableRecord",
            2,layer,70,0,62,colour,6,"CONTINUOUS")
    put(0,"ENDTAB",0,"ENDSEC",0,"SECTION",2,"ENTITIES")
    for x,y,r in holes:
        put(0,"CIRCLE",100,"AcDbEntity",8,"HOLES",100,"AcDbCircle",10,x,20,h-y,30,0,40,r)
    for pts in paths:
        put(0,"LWPOLYLINE",100,"AcDbEntity",8,"OUTLINE",100,"AcDbPolyline",90,len(pts),70,1)
        for x,y in pts:
            put(10,x,20,h-y)
    put(0,"ENDSEC",0,"EOF")
    return ("\r\n".join(tokens)+"\r\n").encode("ascii")
