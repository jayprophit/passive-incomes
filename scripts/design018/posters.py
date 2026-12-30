"""Original geometric poster art; SVG masters, actual print PDFs and PNGs."""
from pathlib import Path
import math,subprocess,sys,json,shutil
from xml.etree import ElementTree as ET
from PIL import Image
OUT=Path(sys.argv[1]).resolve();OUT.mkdir(parents=True,exist_ok=True)
def line(d,stroke,w,opacity=1):
    return f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{w}" opacity="{opacity}" stroke-linecap="round"/>'
def solar():
    bg="#f5e6d2";parts=[f'<rect width="840" height="1188" fill="{bg}"/>']
    parts.append('<circle cx="420" cy="414" r="173" fill="#ba6946"/>')
    for i in range(15):
        yy=569+i*19; amplitude=23+i*1.5; d=f'M96 {yy}'
        for j in range(1,65):
            x=96+j*648/64;y=yy+amplitude*math.sin(j/64*2*math.pi+i*.18)
            d+=f'L{x:.1f} {y:.1f}'
        parts.append(line(d,("#234746","#38645f","#64827a")[i%3],3.8))
    for i in range(9):
        a=(-143+i*12)*math.pi/180
        x=420+215*math.cos(a);y=414+215*math.sin(a)
        parts.append(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="3" fill="#ba6946"/>')
    return "".join(parts)
def tidal():
    parts=['<rect width="840" height="1188" fill="#112e39"/>']
    for i in range(27):
        x=120+i*23
        d=f'M{x} 180'
        for j in range(1,100):
            y=180+j*790/99
            xx=x+(25+16*math.sin(i*.21))*math.sin(j/99*4.1*math.pi+i*.18)+22*math.sin(j/99*math.pi)
            d+=f'L{xx:.1f} {y:.1f}'
        parts.append(line(d,["#80b7ab","#d8d0b5","#4b867f"][i%3],3.1,.95))
    for r in (38,55,74):
        parts.append(f'<circle cx="420" cy="575" r="{r}" fill="none" stroke="#db9966" stroke-width="3"/>')
    return "".join(parts)
def terraces():
    parts=['<rect width="840" height="1188" fill="#ede7d5"/>']
    palettes=["#284c48","#ce8c55","#80988b","#d9c9a8"]
    for row in range(7):
        for col in range(5):
            x=103+col*127;y=159+row*124
            index=(col+row*2)%4
            if (col+row)%2==0:
                parts.append(f'<path d="M{x} {y+104} V{y+43} A43 43 0 0 1 {x+86} {y+43} V{y+104} Z" fill="{palettes[index]}"/>')
                parts.append(f'<path d="M{x+12} {y+94} V{y+46} A31 31 0 0 1 {x+74} {y+46} V{y+94}" fill="none" stroke="#ede7d5" stroke-width="2.6"/>')
            else:
                parts.append(f'<rect x="{x}" y="{y+12}" width="86" height="86" rx="3" fill="{palettes[index]}"/>')
                parts.append(f'<path d="M{x+6} {y+88} L{x+80} {y+21}" stroke="#ede7d5" stroke-width="2.6"/>')
    return "".join(parts)
def run(args):
    return subprocess.run(args,check=True,capture_output=True,text=True)
def svg(content,w,h):
    return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}mm" height="{h}mm" viewBox="0 0 840 1188">{content}</svg>'
proof={}
for key,design in [("solar-arc",solar()),("tidal-lines",tidal()),("terrace-grid",terraces())]:
    master=OUT/(key+".svg");master.write_text(svg(design,210,297),encoding="utf-8");ET.parse(master)
    sizes={}
    for size,w,h in [("A4",210,297),("A3",297,420)]:
        source=OUT/(key+"-"+size+".svg");source.write_text(svg(design,w,h),encoding="utf-8");pdf=OUT/(key+"-"+size+".pdf")
        run(["inkscape",str(source),"--export-type=pdf","--export-filename="+str(pdf)])
        info=run(["pdfinfo",str(pdf)]).stdout
        import re
        dim=re.search(r"Page size:\s+([\d.]+) x ([\d.]+) pts",info);assert dim and "Pages:" in info
        pts=[float(dim.group(i)) for i in (1,2)]
        assert abs(pts[0]-w*72/25.4)<1 and abs(pts[1]-h*72/25.4)<1
        sizes[size]={"mm":[w,h],"pdf_points":pts}
        source.unlink()
    png=OUT/(key+"-A4-300dpi.png")
    run(["inkscape",str(master),"--export-type=png","--export-dpi=300","--export-filename="+str(png)])
    with Image.open(png) as im:
        im.load();assert abs(im.width-round(210*300/25.4))<=1 and abs(im.height-round(297*300/25.4))<=1
        assert im.convert("RGB").getextrema()!=((0,0),(0,0),(0,0))
        sizes["PNG"]={"pixels":list(im.size),"dpi_requested":300}
    # Native PDF rasterization ensures the actual export is decodable.
    preview=OUT/(key+"-preview")
    run(["pdftoppm","-f","1","-l","1","-r","48","-png","-singlefile",str(OUT/(key+"-A4.pdf")),str(preview)])
    with Image.open(preview.with_suffix(".png")) as im:im.load();assert im.width>300 and im.height>450
    proof[key]=sizes
(OUT/"print-qualification.json").write_text(json.dumps(proof,indent=2)+"\n")
print("POSTER_NATIVE",len(proof),"original designs; 6 PDF exports; 3 high-resolution PNGs")
