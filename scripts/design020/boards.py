"""Draw six editable, original storyboard frames and two print layouts."""
import html,json,math,random,subprocess,sys
from pathlib import Path

INK="#102e3b"
PALE="#fff2cc"
RUST="#d6533d"
GOLD="#ffbf5b"
TEAL="#1c6872"
SPINDRIFT="#85c7b9"
SHOTS=[
 ("Wide","Establish the inlet","Lock off on the headland. The fishing boat is still beyond the harbour wall.","swell-01"),
 ("Close-up","Free the line","Cut to the rope lifting from the twin bitts. Hold for the click of the catch.","latch-02"),
 ("Medium","Read the marker","Track past the red channel buoy. The boat crosses behind it from left to right.","swell-03"),
 ("Insert","Find the light","Push in on the lantern as the beam reaches across the water.","winch-02"),
 ("Tracking","Round the harbour wall","Stay low beside the hull. Let the illuminated water lead the bow towards the entrance.","hawser-02"),
 ("Wide","Home water","Return to the opening view with the boat inside the wall. Hold on the reflected light.","swell-02"),
]


def path(d,color,stroke="none",width=0):
    return f'<path d="{d}" fill="{color}" stroke="{stroke}" stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round"/>'


def line(d,c,w):
    return path(d,"none",c,w)


def rect(x,y,w,h,c,r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{c}"/>'


def disk(x,y,r,c):
    return f'<circle cx="{x}" cy="{y}" r="{r}" fill="{c}"/>'


def group(x,y,s,parts):
    return f'<g transform="translate({x} {y}) scale({s})">{"".join(parts)}</g>'


def light(x,y,s,lit):
    bits=[path("M-60 0 L-38 -246 H38 L60 0Z",PALE),path("M0 0 L0 -246 H38 L60 0Z","#dcaa7a"),
        path("M-50 -110 L-44 -176 H44 L50 -110Z",RUST),rect(-70,-254,140,14,INK),
        rect(-38,-314,76,60,INK),rect(-30,-307,60,48,GOLD if lit else TEAL),
        path("M-51 -313 L0 -348 L51 -313Z",RUST),line("M0 -346 V-364",INK,5),disk(0,-365,6,INK),
        line("M-68 -254 V-276 H68 V-254 M-51 -254 V-276 M51 -254 V-276",INK,3),
        line("M-14 -306 V-259 M14 -306 V-259",INK,4),rect(-12,-62,24,62,INK,10),
        rect(-6,-213,12,22,INK,6),rect(-6,-155,12,23,INK,6),rect(-64,-8,128,14,INK)]
    if lit:bits += [disk(0,-282,13,PALE),disk(0,-282,75,"url(#glow)")]
    return group(x,y,s,bits)


def boat(x,y,s):
    return group(x,y,s,[line("M-65 -13 H63 M-55 -15 V-56 H-10 M8 -62 V-104 M6 -96 L-52 -57 M8 -102 L48 -47",INK,3),
        path("M8 -104 L37 -98 L8 -89 Z",RUST),
        path("M-95 -38 L-48 -28 L36 -29 L102 -54 L74 -5 L49 4 H-70Z",INK),
        path("M-90 -35 L-50 -25 L39 -25 L97 -48 L92 -39 L37 -17 L-50 -18 L-86 -26Z",RUST),
        path("M-39 -30 L-34 -69 H21 L35 -30Z",PALE),rect(-40,-73,68,7,RUST),
        rect(-28,-62,18,17,TEAL),rect(-5,-62,22,17,TEAL),rect(-59,-68,12,31,INK),
        disk(48,-17,7,PALE),disk(48,-17,4,INK),line("M-142 6 Q-95 -2 -64 6 T16 6 M28 6 H110 M-107 14 H12",SPINDRIFT,4)])


def buoy(x,y,s):
    return group(x,y,s,[path("M-40 0 L-52 -44 L-18 -117 H18 L52 -44 L40 0Z",RUST),
        path("M-40 -70 L-29 -93 H29 L40 -70Z",PALE),rect(-25,-122,50,10,INK),
        rect(-9,-159,18,38,TEAL),rect(-17,-163,34,7,INK),rect(-11,-178,22,16,GOLD,5),
        rect(-15,-182,30,5,INK),line("M-60 -2 Q-24 7 2 -2 T70 -2",SPINDRIFT,4)])


def coast(x,y,s,lit):
    return group(x,y,s,[path("M-380 118 L-300 20 L-178 -5 L-93 -19 L85 -14 L177 18 L186 42 L255 58 L292 113Z",INK),
        path("M-295 20 L-172 -7 L-94 -21 L86 -17 L175 18 L138 15 L26 1 L-92 -1Z",TEAL),
        light(0,-14,1,lit),rect(-157,-66,82,55,PALE),path("M-169 -65 L-126 -100 L-66 -65Z",RUST),
        rect(-126,-48,22,39,INK),rect(-148,-49,12,18,GOLD),line("M-56 36 L-24 24 H28 M74 38 L132 60",TEAL,7)])


def draw(i):
    rng=random.Random(80+i)
    sky=["#597b8a","#658991","#416578","#254558","#15364b","#142d43"][i]
    base=["#ffbc83","#ffb175","#f58b6a","#ee8060","#d97666","#c77467"][i]
    defs=f'''<defs><linearGradient id="sky" x2="0" y2="1"><stop stop-color="{sky}"/><stop offset="1" stop-color="{base}"/></linearGradient>
    <linearGradient id="water" x2="0" y2="1"><stop stop-color="#488e91"/><stop offset="1" stop-color="#113744"/></linearGradient>
    <radialGradient id="glow"><stop stop-color="#fffadf" stop-opacity=".95"/><stop offset="1" stop-color="#ffc952" stop-opacity="0"/></radialGradient>
    <linearGradient id="beam"><stop stop-color="#fff2aa" stop-opacity=".7"/><stop offset="1" stop-color="#ffda85" stop-opacity="0"/></linearGradient></defs>'''
    parts=[rect(0,0,1280,462,"url(#sky)")]
    for n in range(9):
        x=rng.randrange(-250,1240);y=rng.randrange(55,326);w=rng.randrange(100,375)
        parts.append(f'<g opacity=".17">'+path(f"M{x} {y} q{w*.21} -21 {w*.31} -9 q{w*.27} -39 {w*.4} 0 l{w*.29} 9Z",PALE)+'</g>')
    if i<4:
        parts.extend([disk(930,252+i*48,152,"url(#glow)"),disk(930,252+i*48,66,PALE)])
    else:
        for j in range(42):
            parts.append(disk(rng.randrange(20,1260),rng.randrange(12,220),rng.choice((1,1.7,2.1)),PALE))
    parts.extend([path("M0 350 L94 310 L230 361 L470 330 L700 409 L910 385 L1180 311 L1280 340 V456 H0Z","#446376"),
                  path("M0 390 L206 370 L475 424 L725 439 L966 411 L1143 375 L1280 398 V456 H0Z","#2b5463"),
                  rect(0,448,1280,272,"url(#water)")])
    for j in range(115):
        x=rng.randrange(-70,1270);y=rng.randrange(456,721)
        col=GOLD if abs(x-930)<rng.randrange(35,140) and i<5 else SPINDRIFT
        parts.append(f'<g opacity="{rng.uniform(.2,.84):.2f}">'+rect(x,y,rng.randrange(10,118),rng.choice((2,3,4)),col,2)+'</g>')
    if i in (0,5):
        if i==5:parts.append(path("M316 226 L1280 84 L1280 476Z","url(#beam)"))
        parts.append(coast(315,469,.82,i==5))
        parts.append(buoy(724,515,.52))
        parts.append(boat(1088 if i==0 else 803,478 if i==0 else 565,.70 if i==0 else 1.13))
        parts.append(path("M-10 641 L107 598 L367 621 L502 658 L592 720 H0Z",INK))
        for n in range(3):
            x=582+n*62;y=170+abs(1-n)*26
            parts.append(line(f"M{x} {y} q15 -5 27 10 q8 -14 26 -13",INK,4))
    elif i==1:
        parts.extend([boat(1036,464,.72),path("M0 590 L664 465 L1280 590 V720 H0Z","#95604c")])
        for j in range(7):parts.append(line(f"M{j*235-370} 730 L{j*142+60} 555","#573f3a",6))
        for x,y,s in [(835,537,.81),(443,621,1.14)]:
            parts.append(group(x,y,s,[rect(-117,-36,234,55,INK,15),rect(-69,-253,138,245,INK,21),
                rect(-107,-259,214,42,PALE,12),rect(-93,-275,186,31,TEAL,12),
                line("M-48 -202 V-53",TEAL,9)]))
        rope="M-80 475 Q415 258 505 441 C650 726 346 605 383 477 S779 373 878 386 Q1045 407 1347 72"
        parts.extend([line(rope,INK,42),line(rope,GOLD,31),f'<path d="{rope}" fill="none" stroke="#b8683b" stroke-dasharray="6 13" stroke-width="27"/>'])
    elif i==2:
        parts.extend([coast(182,437,.38,False),boat(656,488,1.47),buoy(981,632,2.66)])
    elif i==3:
        parts.extend([path("M402 334 L1280 110 L1280 575Z","url(#beam)"),light(408,1330,3.5,True)])
    elif i==4:
        parts.extend([path("M186 224 L1280 185 L1280 480Z","url(#beam)"),coast(190,451,.76,True),boat(832,579,3.96),
                      line("M0 608 Q305 630 454 609 T782 609 M61 636 H353 M109 656 H595",SPINDRIFT,6)])
    return '<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1280 720" width="1280" height="720">'+defs+"".join(parts)+"</svg>"


def build(out):
    out.mkdir(parents=True,exist_ok=True)
    project={"title":"The last crossing","fps":24,"shots":[]}
    cards=[]
    for i,(angle,name,direction,sound) in enumerate(SHOTS):
        p=out/f"frame-{i+1:02}.svg"
        p.write_text(draw(i),encoding="utf-8")
        subprocess.run(["inkscape",str(p),"--export-width=1280",f"--export-filename={p.with_suffix('.png')}"],check=True,capture_output=True)
        project["shots"].append({"title":name,"camera":angle,"frames":[84,60,72,48,84,108][i],
                                 "note":direction,"cue":sound,"done":False})
        cards.append(f'<article><img src="{p.name}" alt="{html.escape(name)}"><h2>{i+1:02d} · {name}</h2><p>{angle} / {project["shots"][-1]["frames"]} frames</p><div>{direction}</div><small>Sound cue · {sound}</small></article>')
    subprocess.run(["ffmpeg","-v","error","-y","-framerate","1","-i",out/"frame-%02d.png",
                    "-vf","scale=360:202,tile=2x3:padding=4:margin=4:color=white",
                    "-frames:v","1",out/"Sheet.jpg"],check=True)
    (out/"crossing.json").write_text(json.dumps(project,indent=2)+"\n")
    style="""<style>*{box-sizing:border-box}body{font:16px/1.4 system-ui;color:#103644;margin:3% auto;width:min(92%,1120px)}main{display:grid;grid-template-columns:1fr 1fr;gap:28px}img,.blank{width:100%;aspect-ratio:16/9;background:#f8f7f2;border:1px solid #bac4c4}p,h2{margin:5px 0}h2{font-size:1.12em}small,p{color:#325e64}small{display:block;margin-top:6px}article{break-inside:avoid}.rule{height:2.1em;border-bottom:1px solid #bcc} @media(max-width:620px){main{grid-template-columns:1fr}} @page{size:A4 portrait;margin:12mm} @media print{body{width:100%;margin:0;font-size:9pt}main{grid-template-columns:1fr 1fr;gap:6mm}h1{font-size:16pt;margin:0 0 3mm}p,h2,small{margin:2px 0}article{break-inside:avoid}}</style>"""
    for filename,title,items in [("index","The last crossing · 24 fps",cards),("blank","Shot board",['<article><div class="blank"></div><div class="rule">Camera</div><div class="rule">Action</div><div class="rule">Cue / frames</div></article>']*6)]:
        (out/(filename+".html")).write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{title}</title>{style}</head><body><h1>{title}</h1><main>{"".join(items)}</main></body></html>',encoding="utf-8")


if __name__=="__main__":
    build(Path(sys.argv[1]))
