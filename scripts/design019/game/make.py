"""Original game UI artwork: three palettes, editable vectors and transparent PNGs."""
from pathlib import Path
import subprocess,json,sys
from PIL import Image,ImageDraw
STYLES={
 "moss":{"base":"#193f36","edge":"#7bc9a5","soft":"#3c7262","bright":"#d5f3bc","dark":"#112a26"},
 "ember":{"base":"#4c2c2d","edge":"#efb178","soft":"#9a5b47","bright":"#ffe7b2","dark":"#2e1d25"},
 "tidal":{"base":"#1b3759","edge":"#74c4de","soft":"#316b88","bright":"#d3ecfb","dark":"#12263c"}
}
def svg(w,h,body):return f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">{body}</svg>'
def rect(x,y,w,h,rx,fill,stroke="none",sw=0):return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>'
def path(d,fill,stroke="none",sw=0):return f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round" stroke-linecap="round"/>'
def designs(p):
    base,edge,soft,bright,dark=[p[k] for k in ("base","edge","soft","bright","dark")]
    result={}
    for state,color,y,outline in (("normal",base,0,soft),("hover",soft,0,bright),("pressed",dark,3,edge)):
        b=rect(5,8,290,65,13,dark)+rect(5,3+y,290,65,13,color,outline,3)+rect(15,12+y,270,12,5,edge)+path(f"M19 {52+y} H46 M254 {52+y} H281","none",edge,3)
        result["button-"+state]=(300,80,b)
    result["panel"]=(320,180,rect(4,4,312,172,16,dark,edge,3)+rect(13,13,294,154,10,base)+path("M20 45 H300 M20 151 H300","none",soft,2)+path("M20 25 H38 M282 25 H300","none",edge,4))
    for name,col in (("slot",soft),("slot-selected",bright)):
        result[name]=(80,80,rect(3,3,74,74,12,dark,col,3)+rect(10,10,60,60,9,base)+path("M13 24 V13 H24 M56 67 H67 V56","none",col,3))
    result["bar-frame"]=(240,32,rect(2,2,236,28,9,dark,edge,2)+rect(7,7,226,18,5,base))
    result["bar-fill"]=(224,16,rect(0,0,224,16,4,edge)+rect(4,2,216,4,2,bright))
    shapes={
      "compass":path("M32 8 L43 28 L56 32 L43 37 L32 56 L22 37 L8 32 L22 27 Z","none",bright,4)+path("M32 16 L38 32 L26 32 Z",edge),
      "crate":path("M13 22 L32 12 L51 22 V45 L32 55 L13 45 Z","none",bright,4)+path("M13 22 L32 33 L51 22 M32 33 V55 M22 17 L42 28","none",edge,3),
      "spark":path("M35 6 L13 36 H29 L25 58 L51 25 H34 Z",bright,edge,2),
      "leaf":path("M51 12 Q15 10 13 37 Q16 55 35 48 Q54 40 51 12 Z","none",bright,4)+path("M14 51 L44 19 M25 40 L24 29 M34 31 L43 34","none",edge,3)}
    for name,body in shapes.items():result["icon-"+name]=(64,64,body)
    return result
def make(out):
    result={}
    for skin,p in STYLES.items():
        src=out/"svg"/skin;dst=out/"demo/assets"/skin;src.mkdir(parents=True,exist_ok=True);dst.mkdir(parents=True,exist_ok=True)
        files={}
        for name,(w,h,body) in designs(p).items():
            s=src/(name+".svg");s.write_text(svg(w,h,body));png=dst/(name+".png")
            subprocess.run(["inkscape",str(s),f"--export-filename={png}"],check=True,capture_output=True)
            with Image.open(png) as im:im.load();assert im.size==(w,h) and im.mode=="RGBA"
            files[name]={"pixels":[w,h],"editable_svg":str(s.relative_to(out)),"png":str(png.relative_to(out))}
        result[skin]=files
    (out/"assets.json").write_text(json.dumps(result,indent=2)+"\n")
    # Composite original assets for side-by-side evaluation, not a game screenshot.
    sheet=Image.new("RGB",(1020,650),"#e6e9e7");draw=ImageDraw.Draw(sheet)
    for i,skin in enumerate(STYLES):
        ox=i*340+10;draw.text((ox+10,12),skin.upper(),fill="#182c2b")
        def place(n,x,y,sz=None):
            a=Image.open(out/"demo/assets"/skin/(n+".png"));a.thumbnail(sz or a.size);sheet.paste(a,(ox+x,y),a)
        place("panel",0,35);place("button-normal",10,225);place("button-hover",10,315);place("button-pressed",10,405)
        for j,n in enumerate(("icon-compass","icon-crate","icon-spark","icon-leaf")):
            place("slot-selected" if j==1 else "slot",12+j*76,505,(68,68));place(n,21+j*76,514,(50,50))
        place("bar-frame",45,600);place("bar-fill",52,608,(168,16))
    sheet.save(out/"contact-sheet.png")
if __name__=="__main__":make(Path(sys.argv[1]))
