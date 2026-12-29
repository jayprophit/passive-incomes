#!/usr/bin/env python3
"""Generate original cross-platform CAD, SVG, raster, audio, WebAudio and motion starter assets.

Pure Python standard-library generator. Outputs go under products/OP-xxx/ and evidence
under products/evidence/batch-007-asset-validation.json.
These are original algorithmic starter designs/prototypes; not certified, not print-tested,
not commercial releases. See each pack README for scope and limits.
"""
from __future__ import annotations

import array
import hashlib
import io
import json
import math
import random
import struct
import wave
import zipfile
import zlib
from pathlib import Path
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parent.parent
PRODUCTS = ROOT / "products"
EVIDENCE = PRODUCTS / "evidence"
DATE = "2026-12-29"


def write_zip(path: Path, files: dict[str, bytes | str]):
    path.parent.mkdir(parents=True, exist_ok=True)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        for name, content in sorted(files.items()):
            if isinstance(content, str):
                content = content.encode("utf-8")
            z.writestr(name, content)
    return path


# ==========================================================================
# CAD: STL / DXF / SVG
# ==========================================================================
def _norm(a, b, c):
    u = (b[0] - a[0], b[1] - a[1], b[2] - a[2])
    v = (c[0] - a[0], c[1] - a[1], c[2] - a[2])
    n = (u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0])
    length = math.sqrt(sum(x * x for x in n)) or 1.0
    return tuple(x / length for x in n)


def stl_solid(name: str, tris: list[tuple[tuple[float, float, float], ...]]) -> str:
    out = [f"solid {name}"]
    for a, b, c in tris:
        n = _norm(a, b, c)
        out.append(f"  facet normal {n[0]:.6f} {n[1]:.6f} {n[2]:.6f}")
        out.append("    outer loop")
        for p in (a, b, c):
            out.append(f"      vertex {p[0]:.4f} {p[1]:.4f} {p[2]:.4f}")
        out.append("    endloop")
        out.append("  endfacet")
    out.append(f"endsolid {name}")
    return "\n".join(out)


def extrude_convex(points: list[tuple[float, float]], height: float, z0: float = 0.0) -> list:
    """Extrude a convex polygon (XY) along Z. Returns triangle list."""
    tris = []
    n = len(points)
    top_z = z0 + height
    for i in range(1, n - 1):
        a, b, c = points[0], points[i], points[i + 1]
        tris.append(((a[0], a[1], z0), (c[0], c[1], z0), (b[0], b[1], z0)))
        tris.append(((a[0], a[1], top_z), (b[0], b[1], top_z), (c[0], c[1], top_z)))
    for i in range(n):
        j = (i + 1) % n
        a, b = points[i], points[j]
        tris.append(((a[0], a[1], z0), (b[0], b[1], z0), (b[0], b[1], top_z)))
        tris.append(((a[0], a[1], z0), (b[0], b[1], top_z), (a[0], a[1], top_z)))
    return tris


def regular_polygon(r: float, n: int, rot=0.0):
    return [(r * math.cos(rot + 2 * math.pi * i / n), r * math.sin(rot + 2 * math.pi * i / n)) for i in range(n)]


def ring_prism(r_outer: float, r_inner: float, height: float, segments: int = 48) -> list:
    tris = []
    for i in range(segments):
        t0 = 2 * math.pi * i / segments
        t1 = 2 * math.pi * (i + 1) / segments
        o0 = (r_outer * math.cos(t0), r_outer * math.sin(t0))
        o1 = (r_outer * math.cos(t1), r_outer * math.sin(t1))
        i0 = (r_inner * math.cos(t0), r_inner * math.sin(t0))
        i1 = (r_inner * math.cos(t1), r_inner * math.sin(t1))
        z0, z1 = 0.0, height
        # top ring
        tris += [((o0[0], o0[1], z1), (i1[0], i1[1], z1), (i0[0], i0[1], z1)),
                 ((o0[0], o0[1], z1), (o1[0], o1[1], z1), (i1[0], i1[1], z1))]
        # bottom ring
        tris += [((o0[0], o0[1], z0), (i0[0], i0[1], z0), (i1[0], i1[1], z0)),
                 ((o0[0], o0[1], z0), (i1[0], i1[1], z0), (o1[0], o1[1], z0))]
        # outer and inner walls
        tris += [((o0[0], o0[1], z0), (o1[0], o1[1], z0), (o1[0], o1[1], z1)),
                 ((o0[0], o0[1], z0), (o1[0], o1[1], z1), (o0[0], o0[1], z1))]
        tris += [((i0[0], i0[1], z0), (i1[0], i1[1], z1), (i1[0], i1[1], z0)),
                 ((i0[0], i0[1], z0), (i0[0], i0[1], z1), (i1[0], i1[1], z1))]
    return tris


def box_mesh(w: float, d: float, h: float):
    return extrude_convex([(0, 0), (w, 0), (w, d), (0, d)], h)


def build_cad_pack():
    files = {}
    # ---- STL designs (mm) ----
    stl = {
        "stl/coaster_hex.stl": stl_solid("coaster_hex", extrude_convex(regular_polygon(45, 6), 6)),
        "stl/phone_stand_wedge.stl": stl_solid("phone_stand_wedge", extrude_convex([(0, 0), (70, 0), (0, 16)], 60)),
        "stl/shelf_bracket.stl": stl_solid("shelf_bracket", extrude_convex([(0, 0), (80, 0), (0, 60)], 8)),
        "stl/spacer_ring.stl": stl_solid("spacer_ring", ring_prism(20, 8, 10)),
        "stl/cable_grommet.stl": stl_solid("cable_grommet", ring_prism(18, 12, 4)),
        "stl/game_token_hex.stl": stl_solid("game_token_hex", extrude_convex(regular_polygon(20, 6), 4)),
        "stl/enclosure_lid_plate.stl": stl_solid("enclosure_lid_plate", box_mesh(80, 50, 3)),
        "stl/modular_divider.stl": stl_solid("modular_divider", box_mesh(120, 4, 40)),
        "stl/robot_wheel_hub.stl": stl_solid("robot_wheel_hub", ring_prism(25, 6, 8)),
    }
    for path, content in stl.items():
        files[f"op-251-design-bundles/{path}"] = content

    # ---- DXF (ASCII R12, LINE/CIRCLE only for compatibility) ----
    def dxf(entities):
        lines = ["0", "SECTION", "2", "HEADER", "9", "$ACADVER", "1", "AC1009", "9", "$INSUNITS", "70", "4", "0", "ENDSEC", "0", "SECTION", "2", "ENTITIES"]
        for kind, data in entities:
            if kind == "LINE":
                (x1, y1, x2, y2) = data
                lines += ["0", "LINE", "8", "0", "10", f"{x1:.4f}", "20", f"{y1:.4f}", "30", "0.0", "11", f"{x2:.4f}", "21", f"{y2:.4f}", "31", "0.0"]
            elif kind == "CIRCLE":
                (cx, cy, r) = data
                lines += ["0", "CIRCLE", "8", "0", "10", f"{cx:.4f}", "20", f"{cy:.4f}", "30", "0.0", "40", f"{r:.4f}"]
        lines += ["0", "ENDSEC", "0", "EOF"]
        return "\n".join(lines) + "\n"

    def poly(points, close=True):
        return [("LINE", (points[i][0], points[i][1], points[(i + 1) % len(points)][0], points[(i + 1) % len(points)][1])) for i in range(len(points) if close else len(points) - 1)]

    def rect(w, h, ox=0, oy=0):
        return poly([(ox, oy), (ox + w, oy), (ox + w, oy + h), (ox, oy + h)])

    dxf_files = {
        "dxf/laser_coaster_hex.dxf": dxf(poly(regular_polygon(45, 6)) + [("CIRCLE", (0, 0, 18))]),
        "dxf/enclosure_panel.dxf": dxf(rect(100, 60, -50, -30) + rect(92, 52, -46, -26) + [("CIRCLE", (x, y, 3)) for x, y in [(-40, -22), (40, -22), (-40, 22), (40, 22)]]),
        "dxf/bracket_profile.dxf": dxf(poly([(0, 0), (80, 0), (80, 8), (8, 8), (8, 60), (0, 60)]) + [("CIRCLE", (40, 4, 2.5)), ("CIRCLE", (4, 35, 2.5))]),
        "dxf/storage_divider.dxf": dxf(poly([(0, 0), (120, 0), (120, 40), (90, 40), (90, 20), (30, 20), (30, 40), (0, 40)])),
        "dxf/game_token_hex.dxf": dxf(poly(regular_polygon(20, 6)) + [("CIRCLE", (0, 0, 4))]),
        "dxf/chassis_plate.dxf": dxf(rect(120, 80, -60, -40) + [("CIRCLE", (x, y, 4)) for x, y in [(-45, -25), (45, -25), (-45, 25), (45, 25)]] + [("CIRCLE", (0, 0, 12))]),
        "dxf/sign_plaque.dxf": dxf(rect(160, 60, -80, -30) + rect(148, 48, -74, -24) + [("CIRCLE", (-66, 0, 2.5)), ("CIRCLE", (66, 0, 2.5))]),
        "dxf/box_net.dxf": dxf(rect(90, 60, 0, 0) + rect(0, 60, -60, 0) + rect(90, 60, 90, 0) + rect(0, 60, 0, 60) + rect(0, 60, 0, -60) + rect(0, 60, 0, 120)),
    }
    for path, content in dxf_files.items():
        files[f"op-251-design-bundles/{path}"] = content

    # ---- SVG blueprint sheets ----
    def sheet(title, body, note):
        return f'''<svg xmlns="http://www.w3.org/2000/svg" width="800" height="500" viewBox="0 0 800 500">
<rect width="800" height="500" fill="#f7f9fc"/>
<rect x="20" y="20" width="760" height="460" fill="none" stroke="#1f3864" stroke-width="2"/>
<text x="40" y="54" font-family="Arial,sans-serif" font-size="22" font-weight="bold" fill="#1f3864">{title}</text>
<g transform="translate(400 250)" fill="none" stroke="#1f3864" stroke-width="3">{body}</g>
<text x="40" y="462" font-family="Arial,sans-serif" font-size="14" fill="#4a5568">{note}</text>
</svg>'''
    sheets = {
        "design-sheets/coaster_hex_blueprint.svg": sheet("Hex coaster — top view (mm)", '<polygon points="0,-70 60.6,-35 60.6,35 0,70 -60.6,35 -60.6,-35"/><circle r="28" stroke-dasharray="6 5"/><line x1="-90" y1="0" x2="90" y2="0" stroke="#9aa8bc"/><text x="-88" y="-8" font-size="13" fill="#4a5568" stroke="none">R45 / 6 mm thick</text>', "Original parametric concept. Verify dimensions and material before cutting/printing."),
        "design-sheets/shelf_bracket_blueprint.svg": sheet("Shelf bracket — side profile (mm)", '<polygon points="-90,80 90,80 -90,-70"/><circle cx="50" cy="58" r="12"/><circle cx="-72" cy="-15" r="12"/><text x="-82" y="100" font-size="12" fill="#4a5568" stroke="none">80 × 60 × 8 mm</text>', "Original parametric concept. Not structurally certified; test load before use."),
        "design-sheets/enclosure_panel_blueprint.svg": sheet("Enclosure panel — top view (mm)", '<rect x="-120" y="-75" width="240" height="150"/><rect x="-110" y="-65" width="220" height="130"/><circle cx="-96" cy="-52" r="13"/><circle cx="96" cy="-52" r="13"/><circle cx="-96" cy="52" r="13"/><circle cx="96" cy="52" r="13"/>', "Original parametric concept. Match PCB/connector dimensions before fabrication."),
        "design-sheets/game_token_blueprint.svg": sheet("Game token — top view (mm)", '<polygon points="0,-55 47.6,-27.5 47.6,27.5 0,55 -47.6,27.5 -47.6,-27.5"/><circle r="14"/>', "Original parametric concept for board/game tokens. Not print-tested."),
    }
    for path, content in sheets.items():
        files[f"op-251-design-bundles/{path}"] = content

    files["op-251-design-bundles/README.md"] = """# OP-251 — Design bundle: original CAD, STL and DXF starter designs (prototype)

Original parametric starter designs generated by code, in open formats:

- `stl/` — 9 ASCII STL meshes (millimetres): coaster, phone stand wedge, shelf bracket, spacer ring, cable grommet, game token, enclosure lid plate, modular divider, robot wheel hub.
- `dxf/` — 8 ASCII R12 DXF 2D profiles (LINE/CIRCLE only): laser coaster, enclosure panel, bracket profile, storage divider, game token, chassis plate, sign plaque, box net.
- `design-sheets/` — 4 SVG dimensioned concept sheets.

## Intended use
Starting points for 3D printing, laser cutting, CNC and simple fabrication; use as educational/engineering remix bases.

## Qualification and limits
- These are original generated starter shapes, **not certified designs** and **not tested in CAD software, slicers, printers or cutting machines**.
- No load ratings, tolerances, fasteners, electronics fit, safety certification or manufacturing validation.
- Units are millimetres (STL and DXF intent); verify on import.
- Do not use for structural, safety-critical, load-bearing or regulated applications without engineering review.
- DXF uses only basic LINE/CIRCLE entities for broad compatibility; dimensions/layers are minimal.
- Licence: MIT (inherits repository).
"""

    path = PRODUCTS / "OP-251" / "OP-251_CAD_STL_and_DXF_Design_Bundle.zip"
    write_zip(path, files)
    return path, files


# ==========================================================================
# PNG writer (raster stock images)
# ==========================================================================
def png_bytes(width, height, pixel_fn):
    raw = bytearray()
    for y in range(height):
        raw.append(0)  # filter type 0
        for x in range(width):
            r, g, b = pixel_fn(x, y, width, height)
            raw.extend((max(0, min(255, int(r))), max(0, min(255, int(g))), max(0, min(255, int(b)))))
    def chunk(tag, data):
        return struct.pack(">I", len(data)) + tag + data + struct.pack(">I", zlib.crc32(tag + data) & 0xffffffff)
    sig = b"\x89PNG\r\n\x1a\n"
    ihdr = struct.pack(">IIBBBBB", width, height, 8, 2, 0, 0, 0)
    return sig + chunk(b"IHDR", ihdr) + chunk(b"IDAT", zlib.compress(bytes(raw), 9)) + chunk(b"IEND", b"")


def build_stock_svg_pack():
    files = {}
    folder = "op-270-original-svg-packs"
    # 12 icons
    icons = {
        "home": '<path d="M8 30 L32 10 L56 30" /><path d="M14 28 V54 H50 V28" /><rect x="27" y="38" width="10" height="16"/>',
        "search": '<circle cx="28" cy="28" r="14"/><line x1="39" y1="39" x2="54" y2="54"/>',
        "settings": '<circle cx="32" cy="32" r="8"/><path d="M32 8 V16 M32 48 V56 M8 32 H16 M48 32 H56 M15 15 L21 21 M43 43 L49 49 M49 15 L43 21 M21 43 L15 49"/>',
        "user": '<circle cx="32" cy="22" r="10"/><path d="M12 54 C14 40 22 36 32 36 C42 36 50 40 52 54"/>',
        "folder": '<path d="M6 16 H26 L32 24 H58 V52 H6 Z"/>',
        "file": '<path d="M16 6 H40 L50 18 V58 H16 Z"/><path d="M40 6 V18 H50"/>',
        "calendar": '<rect x="8" y="12" width="48" height="44" rx="4"/><line x1="8" y1="24" x2="56" y2="24"/><line x1="20" y1="8" x2="20" y2="16"/><line x1="44" y1="8" x2="44" y2="16"/><rect x="18" y="32" width="6" height="6"/><rect x="30" y="32" width="6" height="6"/><rect x="42" y="32" width="6" height="6"/>',
        "clock": '<circle cx="32" cy="32" r="22"/><path d="M32 18 V32 L42 40"/>',
        "check": '<circle cx="32" cy="32" r="22"/><path d="M20 32 L29 41 L45 23"/>',
        "warning": '<path d="M32 8 L58 54 H6 Z"/><line x1="32" y1="22" x2="32" y2="38"/><circle cx="32" cy="46" r="1.5"/>',
        "star": '<polygon points="32,6 39,24 58,25 43,37 48,56 32,45 16,56 21,37 6,25 25,24"/>',
        "download": '<path d="M32 10 V38"/><path d="M20 28 L32 40 L44 28"/><path d="M12 46 V54 H52 V46"/>',
    }
    for name, body in icons.items():
        files[f"{folder}/icons/{name}.svg"] = f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64" fill="none" stroke="#1f3864" stroke-width="3" stroke-linecap="round" stroke-linejoin="round">{body}</svg>\n'
    # 6 abstract SVG backgrounds
    backgrounds = {
        "gradient_mesh_01.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720"><defs><linearGradient id="g" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#0f2b5b"/><stop offset=".55" stop-color="#2f6fed"/><stop offset="1" stop-color="#7ec8e3"/></linearGradient><radialGradient id="r" cx=".75" cy=".25" r=".6"><stop offset="0" stop-color="#ffffff" stop-opacity=".55"/><stop offset="1" stop-color="#ffffff" stop-opacity="0"/></radialGradient></defs><rect width="1280" height="720" fill="url(#g)"/><rect width="1280" height="720" fill="url(#r)"/></svg>',
        "blueprint_grid.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720"><defs><pattern id="p" width="40" height="40" patternUnits="userSpaceOnUse"><path d="M40 0H0V40" fill="none" stroke="#8fb7ff" stroke-width="1" stroke-opacity=".35"/></pattern></defs><rect width="1280" height="720" fill="#0d2347"/><rect width="1280" height="720" fill="url(#p)"/><g fill="none" stroke="#dce9ff" stroke-opacity=".7"><rect x="80" y="80" width="1120" height="560"/><circle cx="640" cy="360" r="210"/><line x1="80" y1="360" x2="1200" y2="360"/><line x1="640" y1="80" x2="640" y2="640"/></g></svg>',
        "wave_lines.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720"><rect width="1280" height="720" fill="#0b1324"/>' + ''.join(f'<path d="M0 {180+i*40} C 220 {120+i*40}, 420 {240+i*40}, 640 {180+i*40} S 1060 {240+i*40}, 1280 {180+i*40}" fill="none" stroke="hsl({205+i*8} 90% {55+i*2}%)" stroke-opacity=".65" stroke-width="2"/>' for i in range(9)) + '</svg>',
        "geometric_panels.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720"><rect width="1280" height="720" fill="#f5f7fb"/>' + ''.join(f'<polygon points="{x},{y} {x+180},{y+20} {x+160},{y+190} {x-10},{y+150}" fill="hsl({215+i*18} 55% {72-(i%3)*8}%)" fill-opacity=".7"/>' for i, (x, y) in enumerate([(90, 90), (380, 60), (700, 110), (980, 80), (210, 400), (560, 390), (880, 420)])) + '</svg>',
        "dots_pattern.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720"><defs><radialGradient id="bg" cx=".5" cy=".45" r=".8"><stop offset="0" stop-color="#17345f"/><stop offset="1" stop-color="#07101f"/></radialGradient><pattern id="dots" width="32" height="32" patternUnits="userSpaceOnUse"><circle cx="8" cy="8" r="2" fill="#7fb3ff" fill-opacity=".55"/><circle cx="24" cy="24" r="1.2" fill="#b9d6ff" fill-opacity=".5"/></pattern></defs><rect width="1280" height="720" fill="url(#bg)"/><rect width="1280" height="720" fill="url(#dots)"/></svg>',
        "aurora_bands.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720"><defs><linearGradient id="a" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#050b1a"/><stop offset="1" stop-color="#102a53"/></linearGradient><filter id="blur"><feGaussianBlur stdDeviation="28"/></filter></defs><rect width="1280" height="720" fill="url(#a)"/><g filter="url(#blur)" opacity=".75"><path d="M-50 250 C 250 80 460 420 760 230 S 1160 80 1350 290" fill="none" stroke="#42e8c7" stroke-width="90"/><path d="M-50 360 C 300 190 520 520 820 320 S 1200 210 1350 400" fill="none" stroke="#5d8dff" stroke-width="70"/></g></svg>',
    }
    for name, content in backgrounds.items():
        files[f"{folder}/backgrounds/{name}"] = content
    # 4 PNG raster stock images
    def grad_sky(x, y, w, h):
        t = y / (h - 1)
        r = 250 - 190 * t; g = 150 - 70 * t; b = 110 + 100 * t
        sun = math.hypot(x - w * .72, y - h * .42)
        if sun < h * .18:
            k = 1 - sun / (h * .18)
            r = r * (1 - k) + 255 * k; g = g * (1 - k) + 230 * k; b = b * (1 - k) + 180 * k
        return r, g, b
    def blueprint_grid(x, y, w, h):
        base = (13, 35, 71)
        if x % 40 == 0 or y % 40 == 0: return 35, 65, 110
        if x % 200 == 0 or y % 200 == 0: return 70, 110, 165
        return base
    def forest_hills(x, y, w, h):
        t = y / h
        sky_r = 120 + 100 * t; sky_g = 170 + 40 * t; sky_b = 235 - 30 * t
        hill1 = h * .62 + math.sin(x / 180.0) * 35 + math.sin(x / 71.0) * 12
        hill2 = h * .74 + math.sin(x / 130.0 + 1.7) * 30
        if y > hill2: return 24, 62, 48
        if y > hill1: return 42, 95, 73
        return sky_r, sky_g, sky_b
    rng = random.Random(42)
    stars = [(rng.randrange(640), rng.randrange(360), rng.random() * 0.9 + 0.3) for _ in range(120)]
    def starfield(x, y, w, h):
        r, g, b = 8 + y * 0.08, 12 + y * 0.05, 35 + y * 0.12
        neb = math.sin(x / 97.0) * math.cos(y / 71.0)
        if neb > 0.72: r += 55; g += 25; b += 80
        for sx, sy, s in stars:
            if abs(x - sx * 2) < 1.5 and abs(y - sy * 2) < 1.5:
                return min(255, 180 * s + 70), min(255, 190 * s + 70), min(255, 220 * s + 35)
        return r, g, b
    pngs = {
        "stock-png/sunset_gradient_960x540.png": grad_sky,
        "stock-png/blueprint_grid_960x540.png": blueprint_grid,
        "stock-png/forest_hills_960x540.png": forest_hills,
        "stock-png/starfield_nebula_960x540.png": starfield,
    }
    for name, fn in pngs.items():
        files[f"{folder}/{name}"] = png_bytes(960, 540, fn)
    files[f"{folder}/README.md"] = """# OP-270 — Original SVG packs: icons, backgrounds and stock images (prototype)

Original generated visual asset pack. Includes:

- `icons/` — 12 interface icons in SVG (`64×64` viewBox, stroke style).
- `backgrounds/` — 6 abstract SVG backgrounds (`1280×720`).
- `stock-png/` — 4 raster PNG stock backgrounds (`960×540`), procedurally generated.
- `manifest.json` — file index.

## License and use
MIT (inherits Passive Incomes repository licence). You may use in personal/commercial projects; attribution appreciated. These are original algorithmic designs, not copies of third-party assets.

## Limits
- Prototypes: review aesthetics, dimensions, colour contrast, accessibility and brand fit before commercial sale.
- SVG uses standard shapes/gradients; some older editors may vary. PNG is standard RGB PNG.
- No people, logos, trademarks, copyrighted characters or AI-scraped content. No model releases needed for depicted subjects (none).
- The `preview.html` helps browse the pack in a browser.
"""
    # preview html
    items = ''.join(f'<figure><img src="{n.split(folder+"/")[1]}" alt="{n.split("/")[-1]}"><figcaption>{n.split("/")[-1]}</figcaption></figure>' for n in sorted(files) if n.endswith(('.svg','.png')) and not n.endswith('manifest.json'))
    files[f"{folder}/preview.html"] = f'<!doctype html><meta charset="utf-8"><title>OP-095 preview</title><style>body{{font-family:system-ui;padding:20px}}figure{{display:inline-block;width:180px;margin:8px;vertical-align:top}}img{{width:100%;background:#eee;border:1px solid #ccc}}figcaption{{font-size:11px}}</style><h1>OP-095 SVG / stock pack preview</h1>{items}'
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-270", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    path = PRODUCTS / "OP-270" / "OP-270_Original_SVG_Icons_and_Stock_Images.zip"
    write_zip(path, files)
    return path, files


# ==========================================================================
# Game asset pack
# ==========================================================================
def build_game_pack():
    files = {}
    folder = "op-100-game-asset-pack"
    sprites = {
        "orb_green": '<circle cx="32" cy="32" r="20" fill="#46d17c"/><circle cx="25" cy="25" r="7" fill="#d7ffe7" opacity=".8"/>',
        "orb_red": '<circle cx="32" cy="32" r="20" fill="#ef5350"/><circle cx="25" cy="25" r="7" fill="#ffe1df" opacity=".8"/>',
        "ship": '<polygon points="32,4 44,34 60,48 32,40 4,48 20,34" fill="#dbe7ff" stroke="#1f3864" stroke-width="2"/><circle cx="32" cy="30" r="6" fill="#2f6fed"/>',
        "robot": '<rect x="16" y="22" width="32" height="28" rx="6" fill="#9fb7d9"/><rect x="20" y="10" width="24" height="14" rx="4" fill="#c9d9f2"/><circle cx="26" cy="17" r="3" fill="#1f3864"/><circle cx="38" cy="17" r="3" fill="#1f3864"/><rect x="23" y="33" width="18" height="5" rx="2" fill="#1f3864"/>',
        "coin": '<circle cx="32" cy="32" r="22" fill="#f6c445" stroke="#9a6500" stroke-width="4"/><text x="32" y="40" text-anchor="middle" font-family="Arial" font-weight="bold" font-size="24" fill="#9a6500">$</text>',
        "crate": '<rect x="8" y="8" width="48" height="48" fill="#a8713b" stroke="#5e3b16" stroke-width="4"/><path d="M8 8 L56 56 M56 8 L8 56" stroke="#5e3b16" stroke-width="4"/>',
        "gem": '<polygon points="32,4 54,22 44,58 20,58 10,22" fill="#6fe4e0" stroke="#176b6b" stroke-width="2"/><polyline points="10,22 32,28 54,22" fill="none" stroke="#176b6b" stroke-width="2"/><line x1="32" y1="28" x2="32" y2="58" stroke="#176b6b" stroke-width="2"/>',
        "heart": '<path d="M32 56 C 4 36 8 12 22 12 C 28 12 32 18 32 22 C 32 18 36 12 42 12 C 56 12 60 36 32 56 Z" fill="#ef5b7b"/>',
    }
    for name, body in sprites.items():
        files[f"{folder}/sprites/{name}.svg"] = f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">{body}</svg>\n'
    tiles = {
        "grass": '<rect width="64" height="64" fill="#3e8e41"/>' + ''.join(f'<path d="M{x} 64 Q {x+6} 48 {x+12} 36" stroke="#62b95f" stroke-width="2" fill="none"/>' for x in range(0, 64, 10)),
        "stone": '<rect width="64" height="64" fill="#6b7280"/>' + ''.join(f'<rect x="{x}" y="{y}" width="28" height="20" rx="3" fill="#8b95a3" stroke="#4b5563" stroke-width="2"/>' for x, y in [(2, 4), (33, 6), (8, 28), (36, 34), (2, 54) if False else (20, 50)]),
        "metal": '<rect width="64" height="64" fill="#94a3b8"/><defs><pattern id="s" width="8" height="8" patternUnits="userSpaceOnUse"><path d="M0 8 L8 0" stroke="#cbd5e1" stroke-width="2"/></pattern></defs><rect width="64" height="64" fill="url(#s)"/><rect x="2" y="2" width="60" height="60" fill="none" stroke="#475569" stroke-width="3"/>',
        "water": '<rect width="64" height="64" fill="#2f7fd1"/>' + ''.join(f'<path d="M0 {y} Q 16 {y-6} 32 {y} T 64 {y}" fill="none" stroke="#7cc4ff" stroke-width="2"/>' for y in (12, 28, 44, 60)),
    }
    for name, body in tiles.items():
        files[f"{folder}/tiles/{name}_tile.svg"] = f'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64" viewBox="0 0 64 64">{body}</svg>\n'
    # backgrounds 1280x720 parallax layers
    files[f"{folder}/backgrounds/space_far.svg"] = '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720"><rect width="1280" height="720" fill="#050816"/>' + ''.join(f'<circle cx="{(i*137)%1280}" cy="{(i*89)%720}" r="{(i%5)*0.4+0.6}" fill="#dbe7ff" opacity=".8"/>' for i in range(120)) + '</svg>'
    files[f"{folder}/backgrounds/space_near.svg"] = '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720">' + ''.join(f'<circle cx="{(i*293)%1280}" cy="{(i*171)%720}" r="{(i%3)*1.1+1.4}" fill="#9fc2ff" opacity=".75"/>' for i in range(36)) + '</svg>'
    files[f"{folder}/backgrounds/cave_layers.svg"] = '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720"><rect width="1280" height="720" fill="#10131c"/><path d="M0 520 Q 180 430 360 500 T 760 480 T 1280 520 V720 H0Z" fill="#1c2231"/><path d="M0 600 Q 260 540 520 590 T 1040 570 T 1280 610 V720 H0Z" fill="#262f42"/><path d="M0 660 Q 320 630 640 660 T 1280 650 V720 H0Z" fill="#303b52"/></svg>'
    files[f"{folder}/backgrounds/sky_gradient.svg"] = '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720"><defs><linearGradient id="sky" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#2c5fa8"/><stop offset=".65" stop-color="#8ec5f0"/><stop offset="1" stop-color="#ffe1b8"/></linearGradient></defs><rect width="1280" height="720" fill="url(#sky)"/><circle cx="980" cy="160" r="62" fill="#fff4cc" opacity=".9"/></svg>'
    ui = {
        "button_primary": '<rect x="2" y="2" width="180" height="52" rx="12" fill="#2f6fed" stroke="#1b3d8f" stroke-width="3"/><rect x="8" y="8" width="168" height="16" rx="6" fill="#7fb0ff" opacity=".55"/>',
        "panel_frame": '<rect x="4" y="4" width="232" height="132" rx="14" fill="#16233b" stroke="#7fb3ff" stroke-width="4"/><rect x="16" y="16" width="208" height="108" rx="10" fill="none" stroke="#3b5f97" stroke-width="2"/>',
        "health_bar": '<rect x="2" y="10" width="236" height="28" rx="14" fill="#2b1218" stroke="#7a2334" stroke-width="3"/><rect x="8" y="16" width="150" height="16" rx="8" fill="#ef5350"/>',
        "dialog_box": '<rect x="4" y="4" width="312" height="112" rx="12" fill="#0f1b31" stroke="#b9d6ff" stroke-width="3"/><path d="M48 116 L72 142 L96 116Z" fill="#0f1b31" stroke="#b9d6ff" stroke-width="3"/>',
        "joystick_base": '<circle cx="60" cy="60" r="54" fill="#1d2b46" stroke="#7fb3ff" stroke-width="4"/><circle cx="60" cy="60" r="28" fill="#2f6fed"/><circle cx="52" cy="50" r="8" fill="#bcd7ff" opacity=".7"/>',
    }
    for name, body in ui.items():
        files[f"{folder}/ui/{name}.svg"] = f'<svg xmlns="http://www.w3.org/2000/svg" width="{320 if name=="dialog_box" else 240}" height="{160 if name=="dialog_box" else 140}" viewBox="0 0 {320 if name=="dialog_box" else 240} {160 if name=="dialog_box" else 140}">{body}</svg>\n'
    # animated background loop
    files[f"{folder}/backgrounds/parallax_stars_animated.svg"] = '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720"><rect width="1280" height="720" fill="#050816"/><g>' + ''.join(f'<circle cx="{(i*137)%1280}" cy="{(i*89)%720}" r="{(i%3)*0.5+0.7}" fill="#dbe7ff"><animate attributeName="opacity" values="0.3;1;0.3" dur="{2+(i%5)}s" repeatCount="indefinite"/></circle>' for i in range(80)) + '</g></svg>'
    files[f"{folder}/README.md"] = """# OP-100 — Original game asset pack (prototype)

Original procedurally drawn starter assets in open formats (no third-party IP):

- `sprites/` — 8 SVG sprites (orbs, ship, robot, coin, crate, gem, heart).
- `tiles/` — 4 seamless-style SVG tiles (grass, stone, metal, water).
- `backgrounds/` — 4 SVG backgrounds (space far/near, cave layers, sky gradient) + one animated star loop SVG.
- `ui/` — 5 SVG UI elements (button, panel, health bar, dialog box, joystick).
- `preview.html` — browser contact sheet.
- `manifest.json` — file index.

## Qualification and limits
- Prototype, original generated vector assets. Review style, tile seams, scale, animation compatibility and performance before use.
- SVG animations use SMIL and are supported by many browsers but not every engine; convert/animate in your game engine for production.
- No endorsement by any game engine or platform. No third-party characters, logos or sounds.
- Licence: MIT (inherits Passive Incomes repository).
"""
    items = ''.join(f'<figure><img src="{n.split(folder+"/")[1]}" alt="{n.split("/")[-1]}"><figcaption>{n.split("/")[-1]}</figcaption></figure>' for n in sorted(files) if n.endswith(('.svg','.png')) and 'manifest' not in n)
    files[f"{folder}/preview.html"] = f'<!doctype html><meta charset="utf-8"><title>OP-100 preview</title><style>body{{font-family:system-ui;background:#10141c;color:#eee;padding:20px}}figure{{display:inline-block;width:140px;margin:6px;vertical-align:top}}img{{width:100%;background:#222;border:1px solid #444}}figcaption{{font-size:11px}}</style><h1>OP-100 game asset preview</h1>{items}'
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-100", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    path = PRODUCTS / "OP-100" / "OP-100_Original_Game_Asset_Pack.zip"
    write_zip(path, files)
    return path, files


# ==========================================================================
# Audio synthesis and sound bank
# ==========================================================================
SR = 44100


def env_adsr(n, a=0.01, d=0.05, s=0.6, r=0.1):
    out = []
    total = n / SR
    for i in range(n):
        t = i / SR
        if t < a: v = t / max(a, 1e-9)
        elif t < a + d: v = 1 - (1 - s) * (t - a) / max(d, 1e-9)
        elif t < total - r: v = s
        else: v = s * max(0.0, (total - t) / max(r, 1e-9))
        out.append(v)
    return out


def osc(kind, freq_start, freq_end=None, dur=0.3, amp=0.5, a=0.005, d=0.05, s=0.6, r=0.08):
    n = int(SR * dur)
    env = env_adsr(n, a, d, s, r)
    samples = []
    phase = 0.0
    for i in range(n):
        t = i / n
        f = freq_start if freq_end is None else freq_start + (freq_end - freq_start) * t
        phase += 2 * math.pi * f / SR
        if kind == "sine": v = math.sin(phase)
        elif kind == "square": v = 1.0 if math.sin(phase) >= 0 else -1.0
        elif kind == "saw": v = 2 * ((phase / (2 * math.pi)) % 1.0) - 1
        elif kind == "triangle": v = 2 / math.pi * math.asin(math.sin(phase))
        else: v = math.sin(phase)
        samples.append(amp * env[i] * v)
    return samples


def mix(*tracks):
    length = max(len(t) for t in tracks)
    out = [0.0] * length
    for tr in tracks:
        for i, v in enumerate(tr):
            out[i] += v
    return [max(-1.0, min(1.0, v)) for v in out]


def silence(dur):
    return [0.0] * int(SR * dur)


def pad_to(samples, length):
    return samples + [0.0] * max(0, length - len(samples))


def noise_burst(dur=0.5, amp=0.5, decay=4.0, lowpass=0.08, seed=1):
    rng = random.Random(seed)
    n = int(SR * dur)
    out = []; last = 0.0
    for i in range(n):
        t = i / SR
        e = math.exp(-decay * t)
        white = rng.uniform(-1, 1)
        last += lowpass * (white - last)
        out.append(amp * e * last)
    return out


def wav_bytes(samples):
    ints = array.array("h", (int(max(-1.0, min(1.0, x)) * 32767) for x in samples))
    bio = io.BytesIO()
    with wave.open(bio, "wb") as w:
        w.setnchannels(1); w.setsampwidth(2); w.setframerate(SR)
        w.writeframes(ints.tobytes())
    return bio.getvalue()


def build_audio_pack():
    files = {}
    folder = "op-438-original-sample-libraries"
    sfx = {
        "ui_click.wav": osc("square", 1200, 900, 0.06, 0.35, 0.002, 0.02, 0.2, 0.02),
        "ui_select.wav": osc("sine", 1400, 1500, 0.08, 0.3, 0.002, 0.03, 0.2, 0.03),
        "ui_confirm.wav": mix(osc("sine", 880, 880, 0.18, 0.35), pad_to(osc("sine", 1320, 1320, 0.16, 0.3), int(SR * 0.18))),
        "ui_cancel.wav": osc("sine", 440, 220, 0.22, 0.35),
        "ui_error.wav": mix(osc("square", 160, 160, 0.32, 0.28, 0.005, 0.05, 0.8, 0.08), pad_to(silence(0.04), int(SR * 0.32))),
        "pickup_coin.wav": pad_to(osc("square", 880, 880, 0.07, 0.25), int(SR * .12)) + osc("square", 1320, 1320, 0.07, 0.25) + osc("square", 1760, 1760, 0.12, 0.25),
        "powerup.wav": osc("saw", 300, 1200, 0.5, 0.35, 0.01, 0.08, 0.8, 0.1),
        "laser_shoot.wav": osc("saw", 1600, 200, 0.4, 0.35, 0.002, 0.06, 0.5, 0.15),
        "explosion.wav": noise_burst(0.8, 0.9, 3.2, 0.12, seed=7),
        "jump.wav": osc("triangle", 250, 700, 0.3, 0.4, 0.005, 0.05, 0.5, 0.1),
        "hit.wav": mix(noise_burst(0.18, 0.5, 18, 0.3, seed=3), pad_to(osc("sine", 110, 60, 0.2, 0.5, 0.002, 0.05, 0.3, 0.1), int(SR * 0.18))),
        "shield.wav": osc("sine", 520, 520, 0.5, 0.3, 0.02, 0.1, 0.7, 0.15),
        "notify.wav": pad_to(osc("sine", 988, 988, 0.18, 0.3), int(SR * 0.14)) + osc("sine", 1319, 1319, 0.22, 0.25),
        "whoosh.wav": noise_burst(0.4, 0.5, 2.5, 0.02, seed=11),
    }
    for name, samples in sfx.items():
        files[f"{folder}/sfx/{name}"] = wav_bytes(samples)
    # loops
    def loop_pad(dur=3.0):
        n = int(SR * dur); out = []
        freqs = [110.0, 164.81, 220.0, 277.18]
        for i in range(n):
            t = i / SR
            lfo = 0.55 + 0.25 * math.sin(2 * math.pi * 0.5 * t)
            v = sum(math.sin(2 * math.pi * f * t) for f in freqs) / len(freqs)
            edge = min(1.0, i / (0.15 * SR), (n - i) / (0.15 * SR))
            out.append(0.35 * lfo * edge * v)
        return out
    def loop_arp():
        notes = [220, 330, 440, 330, 392, 330, 523, 392]
        out = []
        step = int(SR * 0.25)
        for idx, f in enumerate(notes):
            seg = osc("triangle", f, f, 0.25, 0.35, 0.005, 0.06, 0.45, 0.08)
            out += pad_to(seg, step)[:step]
        return out
    def loop_drums():
        beat = int(SR * 0.5)
        out = []
        for b in range(4):
            # kick on every beat
            seg = [0.0] * beat
            for i in range(int(SR * 0.18)):
                t = i / SR
                f = 140 * math.exp(-18 * t) + 45
                seg[i] += 0.7 * math.exp(-16 * t) * math.sin(2 * math.pi * f * t)
            if b in (1, 3):
                sn = noise_burst(0.15, 0.45, 20, 0.35, seed=20 + b)
                for i, v in enumerate(sn[:len(seg)]): seg[i] += v
            hat = noise_burst(0.045, 0.25, 55, 0.9, seed=30 + b)
            off = int(SR * 0.25)
            for i, v in enumerate(hat[:len(seg) - off]): seg[off + i] += v
            out += seg
        return out
    def loop_bass():
        notes = [(82.41, 0.5), (82.41, 0.5), (98.0, 0.5), (73.42, 0.5)]
        out = []
        for f, d in notes:
            out += osc("saw", f, f, d, 0.35, 0.01, 0.08, 0.5, 0.1)
        return out
    def loop_drone():
        n = int(SR * 3.0); out = []
        for i in range(n):
            t = i / SR
            edge = min(1.0, i / (0.2 * SR), (n - i) / (0.2 * SR))
            v = 0.45 * math.sin(2 * math.pi * 55 * t) + 0.25 * math.sin(2 * math.pi * 82.5 * t + 0.3) + 0.1 * math.sin(2 * math.pi * 110.5 * t)
            out.append(edge * v * (0.7 + 0.3 * math.sin(2 * math.pi * 0.33 * t)))
        return out
    def loop_rain():
        rng = random.Random(99); n = int(SR * 3.0); out = []; lp = 0.0
        for i in range(n):
            white = rng.uniform(-1, 1)
            lp += 0.18 * (white - lp)
            t = i / SR
            edge = min(1.0, i / (0.1 * SR), (n - i) / (0.1 * SR))
            out.append(0.25 * edge * (0.6 * lp + 0.4 * white * 0.3))
        return out
    loops = {
        "ambient_pad_loop.wav": loop_pad(),
        "synth_arp_loop.wav": loop_arp(),
        "drum_beat_loop.wav": loop_drums(),
        "bass_loop.wav": loop_bass(),
        "space_drone_loop.wav": loop_drone(),
        "rain_noise_loop.wav": loop_rain(),
    }
    for name, samples in loops.items():
        files[f"{folder}/loops/{name}"] = wav_bytes(samples)
    files[f"{folder}/README.md"] = """# OP-438 — Original sample library: synthesized starter sound bank (prototype)

Original procedurally synthesized audio, generated from code (no samples, no third-party recordings):

- `sfx/` — 14 short game/UI sound effects (click, select, confirm, cancel, error, coin, power-up, laser, explosion, jump, hit, shield, notification, whoosh).
- `loops/` — 6 short loops (ambient pad, synth arpeggio, drum beat, bass, space drone, rain noise).

## Format
- Uncompressed PCM WAV, 44.1 kHz, 16-bit mono. Works across Windows, macOS, Linux, iOS, Android and game engines that read WAV.
- Loop files are short starter loops; verify loop seamlessness in your target engine before relying on them.

## Qualification and limits
- **Prototype, not commercial release.** Audio has not been auditioned by a human in a DAW, mastered, normalised to a loudness standard, or checked for loop clicks.
- No Poietek recordings, third-party samples, vocals or copyrighted material are included.
- Licence: MIT (inherits Passive Incomes repository).
"""
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-438", "version": "0.1.0", "format": "PCM WAV 44100 Hz mono 16-bit", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    path = PRODUCTS / "OP-438" / "OP-438_Original_Starter_Sound_Bank.zip"
    write_zip(path, files)
    return path, files


# ==========================================================================
# WebAudio plugin / instrument pack
# ==========================================================================
def build_webaudio_pack():
    files = {}
    folder = "op-052-webaudio-plugin-pack"
    synth_js = """/* Passive Synth Pad — original Web Audio API instrument/plugin prototype (MIT). */
(function (global) {
  function createPad(ctx, options) {
    const o = Object.assign({ waveform: 'sawtooth', cutoff: 900, resonance: 2, gain: 0.12 }, options || {});
    const master = ctx.createGain(); master.gain.value = 0;
    const filter = ctx.createBiquadFilter(); filter.type = 'lowpass'; filter.frequency.value = o.cutoff; filter.Q.value = o.resonance;
    const oscs = [];
    const voices = [0, 7, 12]; // root, fifth, octave semitone offsets
    voices.forEach((semi) => {
      const osc = ctx.createOscillator(); osc.type = o.waveform;
      const g = ctx.createGain(); g.gain.value = 0.33;
      osc.connect(g); g.connect(filter); oscs.push(osc);
    });
    filter.connect(master); master.connect(ctx.destination);
    return {
      start(freq, when) {
        when = when || ctx.currentTime;
        oscs.forEach((osc, i) => {
          const mult = Math.pow(2, ([0, 7, 12][i]) / 12);
          osc.frequency.setValueAtTime(freq * mult, when);
          try { osc.start(when); } catch (e) {}
        });
        master.gain.cancelScheduledValues(when);
        master.gain.setValueAtTime(0.0001, when);
        master.gain.exponentialRampToValueAtTime(o.gain, when + 0.25);
      },
      stop(when) {
        when = when || ctx.currentTime;
        master.gain.cancelScheduledValues(when);
        master.gain.setValueAtTime(Math.max(master.gain.value, 0.0001), when);
        master.gain.exponentialRampToValueAtTime(0.0001, when + 0.4);
        oscs.forEach((osc) => { try { osc.stop(when + 0.45); } catch (e) {} });
      },
      filter, master
    };
  }
  global.PassiveSynth = { createPad };
})(window);
"""
    delay_js = """/* Passive Delay FX — original Web Audio API effect prototype (MIT). */
(function (global) {
  function createDelay(ctx, options) {
    const o = Object.assign({ time: 0.32, feedback: 0.35, mix: 0.35 }, options || {});
    const input = ctx.createGain(), output = ctx.createGain();
    const dry = ctx.createGain(), wet = ctx.createGain();
    const delay = ctx.createDelay(2.0); delay.delayTime.value = o.time;
    const fb = ctx.createGain(); fb.gain.value = o.feedback;
    dry.gain.value = 1 - o.mix; wet.gain.value = o.mix;
    input.connect(dry); dry.connect(output);
    input.connect(delay); delay.connect(fb); fb.connect(delay); delay.connect(wet); wet.connect(output);
    return { input, output, delay, feedback: fb, dry, wet };
  }
  global.PassiveDelay = { createDelay };
})(window);
"""
    html = """<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>OP-052 Web Audio plugin demo</title>
<style>body{font-family:system-ui;background:#101827;color:#e8eefc;padding:20px;max-width:760px;margin:auto}button{padding:12px 16px;margin:6px;border-radius:10px;border:0;background:#2f6fed;color:#fff;font-size:1rem}button.off{background:#39465e}.card{background:#18233a;border:1px solid #33435f;border-radius:14px;padding:16px;margin:12px 0}small{color:#a9b7cf}</style></head>
<body><h1>OP-052 Web Audio instrument &amp; effect demo</h1><small>Prototype: requires a user tap/click to start audio (browser autoplay policy). Use headphones at moderate volume.</small>
<div class="card"><h2>Synth pad</h2><button id="padBtn">Play A minor pad</button><button id="stopBtn" class="off">Stop</button><p><small>Script: <code>synth-pad.js</code> · preset: <code>presets.json</code></small></p></div>
<div class="card"><h2>Delay effect</h2><button id="fxBtn">Play note through delay</button><p><small>Script: <code>delay-fx.js</code></small></p></div>
<script src="synth-pad.js"></script><script src="delay-fx.js"></script>
<script>
let ctx, pad, lastTime = 0;
function audio(){ if(!ctx) ctx = new (window.AudioContext || window.webkitAudioContext)(); if(ctx.state === 'suspended') ctx.resume(); return ctx; }
document.getElementById('padBtn').addEventListener('click', () => { const c = audio(); if(pad) { try { pad.stop(); } catch(e){} } const t = Math.max(c.currentTime, lastTime + 0.05); lastTime = t; pad = PassiveSynth.createPad(c, {waveform:'sawtooth', cutoff:1100, resonance:2.5, gain:0.10}); pad.start(220, t); });
document.getElementById('stopBtn').addEventListener('click', () => { if(pad) pad.stop(); });
document.getElementById('fxBtn').addEventListener('click', () => { const c = audio(); const fx = PassiveDelay.createDelay(c, {time:0.3, feedback:0.4, mix:0.4}); const osc = c.createOscillator(); const g = c.createGain(); osc.type='triangle'; osc.frequency.value=523.25; g.gain.value=0.12; osc.connect(g); g.connect(fx.input); fx.output.connect(c.destination); const t=c.currentTime; g.gain.setValueAtTime(0.15,t); g.gain.exponentialRampToValueAtTime(0.001,t+0.6); osc.start(t); osc.stop(t+0.65); });
</script></body></html>"""
    files[f"{folder}/demo.html"] = html
    files[f"{folder}/synth-pad.js"] = synth_js
    files[f"{folder}/delay-fx.js"] = delay_js
    files[f"{folder}/presets.json"] = json.dumps({"presets": [
        {"name": "Warm pad", "waveform": "sawtooth", "cutoff": 900, "resonance": 2, "gain": 0.1, "notes": "A minor"},
        {"name": "Bright pad", "waveform": "triangle", "cutoff": 2200, "resonance": 1.2, "gain": 0.11, "notes": "A minor"},
        {"name": "Hollow square", "waveform": "square", "cutoff": 700, "resonance": 3, "gain": 0.08, "notes": "A minor"}
    ], "effects": [{"name": "Echo", "time": 0.32, "feedback": 0.35, "mix": 0.35}]}, indent=2)
    files[f"{folder}/README.md"] = """# OP-052 — WebAudio instrument & effect plugin pack (prototype)

Original browser-native audio plugin prototypes using the standard Web Audio API. They run in modern browsers on Windows, macOS, Linux, iOS/iPadOS and Android without builds, installers or third-party libraries.

- `demo.html` — open in a browser, tap Play. (Audio needs a user gesture; use headphones at moderate volume.)
- `synth-pad.js` — `PassiveSynth.createPad(ctx, options)`; three-voice detuned pad (root/fifth/octave) with low-pass filter and envelope.
- `delay-fx.js` — `PassiveDelay.createDelay(ctx, options)`; feedback delay with dry/wet mix.
- `presets.json` — starter presets and effect settings.

## Intended use and limits
- Prototype only — **not tested by listening** on this device; verify sound quality, levels, clicks and browser compatibility.
- These are Web Audio API modules/demos, **not** native VST/AU/AAX plugins. A future choice is wrapping the same DSP ideas in a native plugin format/build.
- No samples or third-party assets. No audio worklet; runs on main thread.
- Licence: MIT (inherits Passive Incomes repository).
"""
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-052", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    path = PRODUCTS / "OP-052" / "OP-052_WebAudio_Instrument_and_Effect_Plugin_Pack.zip"
    write_zip(path, files)
    return path, files


# ==========================================================================
# Motion / animation templates
# ==========================================================================
def build_motion_pack():
    files = {}
    folder = "op-142-motion-templates"
    svg_animations = {
        "loop_pulse.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720"><rect width="1280" height="720" fill="#081226"/><g fill="none" stroke="#4da3ff" stroke-width="4">' + ''.join(f'<circle cx="640" cy="360" r="20"><animate attributeName="r" values="20;300" dur="3s" begin="{i*0.75}s" repeatCount="indefinite"/><animate attributeName="opacity" values="0.9;0" dur="3s" begin="{i*0.75}s" repeatCount="indefinite"/></circle>' for i in range(4)) + '</g><circle cx="640" cy="360" r="14" fill="#d7ecff"/></svg>',
        "loop_orbit.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720"><rect width="1280" height="720" fill="#0a0f20"/><circle cx="640" cy="360" r="180" fill="none" stroke="#2c4b80" stroke-width="2"/><g><circle cx="820" cy="360" r="16" fill="#66e0c2"><animateTransform attributeName="transform" type="rotate" from="0 640 360" to="360 640 360" dur="6s" repeatCount="indefinite"/></circle></g><g><circle cx="760" cy="360" r="10" fill="#ff7d9c"><animateTransform attributeName="transform" type="rotate" from="360 640 360" to="0 640 360" dur="4s" repeatCount="indefinite"/></circle></g><circle cx="640" cy="360" r="34" fill="#f4c95d"/></svg>',
        "loop_wave.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720"><rect width="1280" height="720" fill="#06131a"/><defs><linearGradient id="w" x1="0" y1="0" x2="1" y2="0"><stop offset="0" stop-color="#39d2c0"/><stop offset="1" stop-color="#4d7dff"/></linearGradient></defs>' + ''.join(f'<path d="M-100 {300+i*24} C 200 {220+i*24} 420 {380+i*24} 680 {300+i*24} S 1080 {380+i*24} 1380 {300+i*24}" fill="none" stroke="url(#w)" stroke-width="3" stroke-opacity=".7"><animateTransform attributeName="transform" type="translate" values="0 0; -120 0; 0 0" dur="{3+i*0.4}s" repeatCount="indefinite"/></path>' for i in range(7)) + '</svg>',
        "loop_grid_scan.svg": '<svg xmlns="http://www.w3.org/2000/svg" width="1280" height="720" viewBox="0 0 1280 720"><rect width="1280" height="720" fill="#071028"/><defs><pattern id="g" width="48" height="48" patternUnits="userSpaceOnUse"><path d="M48 0H0V48" fill="none" stroke="#1f4f8f" stroke-width="1"/></pattern></defs><rect width="1280" height="720" fill="url(#g)"/><rect x="0" y="0" width="1280" height="5" fill="#5fe1ff" opacity=".8"><animate attributeName="y" values="0;715;0" dur="5s" repeatCount="indefinite"/></rect></svg>',
    }
    for name, content in svg_animations.items():
        files[f"{folder}/svg_loops/{name}"] = content
    files[f"{folder}/html/title_card.html"] = '<!doctype html><meta charset="utf-8"><title>Motion title card</title><style>html,body{margin:0;height:100%;background:#071028;color:#eaf2ff;font-family:system-ui;display:grid;place-items:center;overflow:hidden}.card{text-align:center;animation:in 1.2s cubic-bezier(.2,.8,.2,1) both}h1{font-size:clamp(2rem,7vw,5rem);margin:0;letter-spacing:.03em}.sub{opacity:.8;animation:in 1.2s .35s both}@keyframes in{from{opacity:0;transform:translateY(24px) scale(.98)}to{opacity:1;transform:none}}</style><div class="card"><h1>Your Title</h1><div class="sub">Subtitle · Your Brand</div></div>'
    files[f"{folder}/html/lower_third.html"] = '<!doctype html><meta charset="utf-8"><title>Motion lower third</title><style>html,body{margin:0;height:100%;background:#0b1220;font-family:system-ui;overflow:hidden}.wrap{position:absolute;left:6%;bottom:8%;color:#fff}.bar{height:6px;background:#4da3ff;width:0;animation:grow .8s ease-out forwards}.box{margin-top:10px;background:rgba(10,20,40,.85);padding:14px 22px;border-left:4px solid #4da3ff;animation:slide .8s .2s both}h2{margin:0;font-size:clamp(1.2rem,3vw,2rem)}p{margin:4px 0 0;opacity:.8}@keyframes grow{to{width:min(520px,80vw)}}@keyframes slide{from{opacity:0;transform:translateX(-20px)}to{opacity:1;transform:none}}</style><div class="wrap"><div class="bar"></div><div class="box"><h2>Speaker Name</h2><p>Role · Organisation</p></div></div>'
    files[f"{folder}/html/loading_spinner.html"] = '<!doctype html><meta charset="utf-8"><title>Motion loading spinner</title><style>html,body{margin:0;height:100%;background:#081226;display:grid;place-items:center}.ring{width:88px;height:88px;border-radius:50%;border:8px solid #1e3a5f;border-top-color:#5fe1ff;animation:spin 1s linear infinite}@keyframes spin{to{transform:rotate(360deg)}}</style><div class="ring" aria-label="Loading"></div>'
    files[f"{folder}/storyboard.md"] = """# OP-142 — Motion storyboard template

| Shot | Time | Visual | Motion | Audio | On-screen text |
|---|---:|---|---|---|---|
| 1 | 0.0–2.0s | Brand background gradient | Slow zoom / fade in | Soft intro | Product name |
| 2 | 2.0–5.0s | Problem screenshot/illustration | Slide in | UI click | Pain point headline |
| 3 | 5.0–8.0s | Product demo screen capture | Callout highlight | Confirm chime | One outcome |
| 4 | 8.0–10.0s | CTA + URL | Pulse on button | Soft outro | Get the bundle |
"""
    files[f"{folder}/README.md"] = """# OP-142 — Motion, animation and video template pack (prototype)

Cross-platform motion starter templates in open, browser-native formats:

- `svg_loops/` — 4 animated SVG loops (`1280×720`) using SMIL: pulse rings, orbit, wave lines, grid scan.
- `html/` — 3 CSS/HTML motion templates: title card, lower third, loading spinner.
- `storyboard.md` — simple 4-shot storyboard template.

## About video files
No encoded MP4/WebM video is included: this build environment (iOS) has no video encoder/ffmpeg and no Node/native toolchain to produce and verify one. These animated SVG/HTML templates play in modern browsers on Windows, macOS, Linux, iOS/iPadOS and Android, and can be screen-recorded or rendered to video on a desktop (for example with OBS, QuickTime or ffmpeg) once reviewed. A video export pipeline is a future improvement.

## Qualification and limits
- Prototype templates; not tested across every browser/animation engine. SMIL animation support varies (Chromium, Firefox and Safari generally support it; some older tools do not).
- No third-party footage, music, fonts or trademarks. English text only.
- Licence: MIT (inherits Passive Incomes repository).
"""
    files[f"{folder}/manifest.json"] = json.dumps({"pack": "OP-142", "version": "0.1.0", "files": sorted(k for k in files if k.startswith(folder))}, indent=2)
    path = PRODUCTS / "OP-142" / "OP-142_Motion_Animation_and_Video_Templates.zip"
    write_zip(path, files)
    return path, files


# ==========================================================================
# Validate packs and write evidence manifest
# ==========================================================================
def inspect_zip(path, expect=()):
    files = {}
    with zipfile.ZipFile(path) as zf:
        bad = zf.testzip()
        for info in zf.infolist():
            if info.is_dir(): continue
            raw = zf.read(info)
            ext = Path(info.filename).suffix.lower()
            rec = {"bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()}
            if ext == ".svg":
                try:
                    ET.fromstring(raw); rec["xml"] = "PASS"
                except Exception as e: rec["xml"] = "FAIL:" + str(e)
            if ext == ".json":
                try:
                    json.loads(raw.decode("utf-8")); rec["json"] = "PASS"
                except Exception as e: rec["json"] = "FAIL:" + str(e)
            if ext == ".dxf":
                txt = raw.decode("utf-8", "ignore")
                rec["dxf"] = "PASS" if "SECTION" in txt and "ENTITIES" in txt and "EOF" in txt else "FAIL"
                rec["entities"] = txt.count("\nLINE\n") + txt.count("\nCIRCLE\n")
            if ext == ".stl":
                txt = raw.decode("utf-8", "ignore")
                rec["facets"] = txt.count("facet normal")
                rec["stl"] = "PASS" if txt.startswith("solid ") and "endsolid" in txt and rec["facets"] > 0 else "FAIL"
            if ext == ".wav":
                try:
                    with wave.open(io.BytesIO(raw), "rb") as w:
                        rec["wav"] = "PASS"
                        rec["channels"] = w.getnchannels(); rec["rate"] = w.getframerate(); rec["frames"] = w.getnframes()
                        rec["duration_s"] = round(w.getnframes() / w.getframerate(), 3)
                except Exception as e: rec["wav"] = "FAIL:" + str(e)
            if ext == ".png":
                rec["png"] = "PASS" if raw.startswith(b"\x89PNG\r\n\x1a\n") else "FAIL"
                if rec["png"] == "PASS":
                    rec["width"], rec["height"] = struct.unpack(">II", raw[16:24])
            files[info.filename] = rec
    missing_expect = [x for x in expect if not any(x in n for n in files)]
    return {"sha256": hashlib.sha256(path.read_bytes()).hexdigest(), "bytes": path.stat().st_size,
            "zip_integrity": "PASS" if bad is None else "FAIL", "files": files, "missing_expected": missing_expect}


def main():
    PRODUCTS.mkdir(exist_ok=True); EVIDENCE.mkdir(exist_ok=True)
    built = {}
    p, _ = build_cad_pack(); built[str(p.relative_to(ROOT))] = inspect_zip(p, ["stl/", "dxf/", "design-sheets/"])
    p, _ = build_stock_svg_pack(); built[str(p.relative_to(ROOT))] = inspect_zip(p, ["icons/", "backgrounds/", "stock-png/"])
    p, _ = build_game_pack(); built[str(p.relative_to(ROOT))] = inspect_zip(p, ["sprites/", "tiles/", "backgrounds/", "ui/"])
    p, _ = build_audio_pack(); built[str(p.relative_to(ROOT))] = inspect_zip(p, ["sfx/", "loops/"])
    p, _ = build_webaudio_pack(); built[str(p.relative_to(ROOT))] = inspect_zip(p, ["demo.html", "synth-pad.js", "delay-fx.js", "presets.json"])
    p, _ = build_motion_pack(); built[str(p.relative_to(ROOT))] = inspect_zip(p, ["svg_loops/", "html/", "storyboard.md"])
    manifest = {"batch": "004", "date": DATE, "scope": "Original generated creative and CAD starter assets. Structural/XML/JSON/WAV/ZIP checks only; no CAD/print/audio/browser manual testing; not commercial releases.", "packs": built}
    (EVIDENCE / "batch-007-asset-validation.json").write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    for path, info in built.items():
        bad = []
        for name, rec in info["files"].items():
            for k, v in rec.items():
                if isinstance(v, str) and v.startswith("FAIL"): bad.append((name, k, v))
        print(path, info["bytes"], "bytes", len(info["files"]), "files", "zip", info["zip_integrity"], "issues", len(bad), "missing", info["missing_expected"])


if __name__ == "__main__":
    main()
