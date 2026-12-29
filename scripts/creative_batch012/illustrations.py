"""Original schematic stock illustrations; use Inkscape for PNG export."""
import argparse, math, subprocess
from pathlib import Path

def svg(title,subtitle,body,theme):
    bg,ink,muted,accent,secondary=("#eef4ef","#17323b","#5a706e","#157e70","#c96826") if theme=="light" else ("#10252e","#eaf3ed","#a9c0b9","#73dbbb","#f3ae66")
    body=body.format(ink=ink,muted=muted,accent=accent,secondary=secondary,bg=bg)
    return f'''<svg xmlns="http://www.w3.org/2000/svg" width="1600" height="1000" viewBox="0 0 1600 1000">
<title>{title}</title><desc>{subtitle}</desc><defs><marker id="arrow" markerWidth="8" markerHeight="8" refX="7" refY="4" orient="auto"><path d="M0 0 L8 4 L0 8 Z" fill="{ink}"/></marker></defs>
<rect width="1600" height="1000" fill="{bg}"/><g font-family="DejaVu Sans, sans-serif" fill="{ink}">
<text x="90" y="116" font-size="52" font-weight="bold">{title}</text><text x="90" y="158" font-size="23" fill="{muted}">{subtitle}</text>
<path d="M90 190 H1510" stroke="{muted}" stroke-width="2"/>{body}
<path d="M90 914 H1510" stroke="{muted}" stroke-width="2"/>
<text x="90" y="955" font-size="20" fill="{muted}">FIELDNOTES • conceptual diagram • not to scale</text></g></svg>'''
def optic():
    return '''<path d="M220 655 H1380" stroke="{ink}" stroke-width="12"/><path d="M800 272 V810" stroke="{muted}" stroke-width="3" stroke-dasharray="13 13"/>
<path d="M394 249 L800 655" stroke="{secondary}" stroke-width="10" fill="none" marker-end="url(#arrow)"/><path d="M800 655 L1206 249" stroke="{accent}" stroke-width="10" fill="none" marker-end="url(#arrow)"/>
<path d="M729 584 A100 100 0 0 1 800 555 M800 555 A100 100 0 0 1 871 584" stroke="{ink}" stroke-width="4" fill="none"/>
<circle cx="800" cy="655" r="12" fill="{ink}"/><text x="262" y="245" font-size="30" fill="{secondary}">Incident ray</text><text x="1120" y="245" font-size="30" fill="{accent}">Reflected ray</text><text x="822" y="314" font-size="27">Normal</text>
<text x="713" y="535" font-size="29">θi</text><text x="857" y="535" font-size="29">θr</text><text x="967" y="740" font-size="32">θi = θr</text><text x="260" y="740" font-size="26">Reflecting surface</text>'''
def vector():
    return '''<path d="M360 710 H1300 M360 710 V240" stroke="{muted}" stroke-width="3"/><path d="M360 710 L820 710" stroke="{secondary}" stroke-width="10" marker-end="url(#arrow)"/><path d="M820 710 L1120 370" stroke="{accent}" stroke-width="10" marker-end="url(#arrow)"/><path d="M360 710 L1120 370" stroke="{ink}" stroke-width="8" marker-end="url(#arrow)"/><path d="M360 710 L660 370 H1120" fill="none" stroke="{muted}" stroke-width="3" stroke-dasharray="12 12"/>
<circle cx="360" cy="710" r="11" fill="{ink}"/><text x="555" y="768" font-size="31" fill="{secondary}">Vector A</text><text x="1050" y="570" font-size="31" fill="{accent}">Vector B</text><text x="595" y="475" font-size="34">A + B</text><text x="360" y="825" font-size="26">Place the tail of B at the head of A.</text>'''
def wave():
    body='''<path d="M220 540 H1380 M220 300 V790" stroke="{muted}" stroke-width="3"/><path d="M220 362 H1380 M220 718 H1380" stroke="{muted}" stroke-width="2" stroke-dasharray="9 10"/>'''
    pts=[(220+i*1160/250,540-178*math.sin(i*4*math.pi/250)) for i in range(251)]
    body+= '<polyline points="'+' '.join(f'{x:.1f},{y:.1f}' for x,y in pts)+'" fill="none" stroke="{accent}" stroke-width="8"/>'
    body+='''<path d="M365 340 V270 M945 340 V270 M365 290 H945" stroke="{ink}" stroke-width="3"/><text x="655" y="270" font-size="27" text-anchor="middle">One wavelength λ</text><path d="M1235 540 V362 M1218 362 H1252 M1218 540 H1252" stroke="{secondary}" stroke-width="4"/><text x="1260" y="450" font-size="25" fill="{secondary}">Amplitude</text><text x="220" y="835" font-size="26">Displacement versus position</text>'''
    return body
def main(out):
    out.mkdir(parents=True,exist_ok=True)
    for key,title,desc,body in [("reflection","Reflection","Angles measured from the surface normal",optic()),("vectors","Vector addition","Head-to-tail construction",vector()),("wave","Sinusoidal wave","Wavelength and amplitude",wave())]:
        for theme in ("light","dark"):
            p=out/f"{key}-{theme}.svg";p.write_text(svg(title,desc,body,theme),encoding="utf-8")
            subprocess.run(["inkscape",str(p),"--export-type=png",f"--export-filename={p.with_suffix('.png')}"],check=True,capture_output=True)
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("output",type=Path);main(p.parse_args().output)
