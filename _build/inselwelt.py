#!/usr/bin/env python3
# Startseite tikabi.de: die Inselwelt (Weltkugel, Quiz, Weltkarte, fünf Inseln).
# Live seit Dezember 2026. Entstanden aus website-weltkugel-prototyp/build_v2.py.
# Aufruf:  python3 _build/inselwelt.py   -> schreibt _build/pages/index.html (eigene Seite ohne layout.html),
# danach wie immer  python3 _build/build.py  (setzt Titel, Canonical und JSON-LD ein).
import math, random, json, sys
from pathlib import Path

OUT = sys.argv[1] if len(sys.argv) > 1 else str(Path(__file__).resolve().parent / 'pages' / 'index.html')

def blob(cx, cy, rx, ry, seed, n=30, amp=.2):
    r = random.Random(seed); ph = [r.uniform(0, 6.28) for _ in range(4)]
    pts = []
    for i in range(n):
        a = 2*math.pi*i/n
        k = 1+amp*(.55*math.sin(2*a+ph[0])+.3*math.sin(3*a+ph[1])+.2*math.sin(5*a+ph[2])+.12*math.sin(7*a+ph[3]))
        pts.append((cx+rx*k*math.cos(a), cy+ry*k*math.sin(a)))
    d = f"M{pts[0][0]:.1f},{pts[0][1]:.1f}"
    for i in range(n):
        p0 = pts[i-1]; p1 = pts[i]; p2 = pts[(i+1) % n]; p3 = pts[(i+2) % n]
        c1 = (p1[0]+(p2[0]-p0[0])/6, p1[1]+(p2[1]-p0[1])/6); c2 = (p2[0]-(p3[0]-p1[0])/6, p2[1]-(p3[1]-p1[1])/6)
        d += f"C{c1[0]:.1f},{c1[1]:.1f} {c2[0]:.1f},{c2[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}"
    return d+"Z"

def scaled(d_cx, d_cy, k, d):
    return f'<path class="contour" d="{d}" transform="translate({d_cx} {d_cy}) scale({k}) translate({-d_cx} {-d_cy})"/>'

ICON = {
 'book': '<path d="M4 4h11a3 3 0 013 3v13H7a3 3 0 01-3-3V4zM4 17a3 3 0 013-3h11"/>',
 'lens': '<circle cx="11" cy="11" r="7"/><path d="M21 21l-5-5"/>',
 'screen': '<rect x="4" y="5" width="16" height="11" rx="1.5"/><path d="M2 20h20"/>',
 'gear': '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M2 12h3M19 12h3M4.9 4.9l2.1 2.1M17 17l2.1 2.1M4.9 19.1L7 17M17 7l2.1-2.1"/>',
 'check': '<path d="M9 4h6l1 2h3v15H5V6h3z"/><path d="M9 13l2 2 4-4"/>',
 'eye': '<path d="M2 12s3.6-7 10-7 10 7 10 7-3.6 7-10 7S2 12 2 12z"/><circle cx="12" cy="12" r="3"/>',
 'brush': '<path d="M14 4l6 6-9 9H5v-6z"/><path d="M13 5l6 6"/>',
 'plus': '<path d="M12 5v14M5 12h14"/>',
 'cup': '<path d="M4 8h13v5a5 5 0 01-5 5H9a5 5 0 01-5-5z"/><path d="M17 9h2a2 2 0 010 4h-2M6 3v2M10 3v2M14 3v2"/>',
 'doc': '<path d="M14 3H6v18h12V7z"/><path d="M14 3v4h4M9 13h6M9 17h4"/>',
 'chat': '<path d="M4 5h16v11H9l-5 4V5z"/>',
 'home': '<path d="M3 11l9-8 9 8M5 10v10h5v-6h4v6h5V10"/>',
}

# --- Weltkarte (1000 x 560) ---
WORLD = [
 # id, name, zeile, cx, cy, rx, ry, seed, icon
 ('buecherinsel', 'Bücherinsel', 'Selbst machen, mit Anleitung', 210, 175, 120, 70, 3, 'book'),
 ('klarsicht', 'Klarsicht-Insel', 'Feedback zu deiner Website, automatisch', 790, 160, 115, 65, 7, 'lens'),
 ('gestaltungsinsel', 'Gestaltungsinsel', 'Deine Website gestalten lassen', 800, 410, 150, 88, 11, 'screen'),
 ('helferinsel', 'Helferinsel', 'Kleine KI-Helfer für deinen Alltag', 525, 285, 110, 62, 5, 'gear'),
 ('heimatinsel', 'Heimatinsel', 'Lerne mich kennen', 330, 432, 78, 40, 9, 'house'),
]
START = (95, 470)

def world_svg():
    g = []
    for k, (cx, cy, rx, ry, sd) in enumerate([(70, 300, 40, 22, 41), (590, 470, 34, 18, 42), (640, 520, 46, 20, 43), (960, 290, 26, 40, 44)]):
        g.append(f'<path class="land small" d="{blob(cx,cy,rx,ry,sd)}"/>')
    for (iid, name, zeile, cx, cy, rx, ry, sd, ic) in WORLD:
        d = blob(cx, cy, rx, ry, sd)
        g.append(f'<g class="world-isle" data-isle="{iid}"><path class="land" d="{d}"/>{scaled(cx,cy,.68,d)}{scaled(cx,cy,.38,d)}</g>')
    routes = []
    for (iid, name, zeile, cx, cy, rx, ry, sd, ic) in WORLD:
        mx, my = (START[0]+cx)/2, min(START[1], cy)-140
        routes.append(f'<path id="route-{iid}" class="route" d="M{START[0]},{START[1]} Q{mx},{my} {cx},{cy}"/>')
    compass = '<g class="compass" transform="translate(955 60)"><circle r="20"/><path d="M0-30V30M-30 0H30" stroke-linecap="round"/><path d="M0-20L5 0 0 20-5 0z" fill="#FF0098" stroke="none"/><text y="-36" text-anchor="middle">N</text></g>'
    return f'<svg id="worldSvg" class="world" viewBox="0 0 1000 560" aria-hidden="true">{"".join(g)}{"".join(routes)}{compass}<g id="plane" class="plane" transform="translate({START[0]} {START[1]})">{PLANE}</g></svg>'

PLANE = '<g transform="scale(1.4)"><path d="M0-14 L2.4-6 L13 0 L13 2.6 L2.4 0 L1.6 8 L5 11 L5 13 L0 11.5 L-5 13 L-5 11 L-1.6 8 L-2.4 0 L-13 2.6 L-13 0 L-2.4-6Z" fill="#fff"/></g>'

# Illustrierte Insel-Symbole (64 x 64), in Markenfarben
ART = {
 'book': '''<path d="M6 22v26c9-3 18-2 26 3 8-5 17-6 26-3V22c-9-3-18-2-26 3-8-5-17-6-26-3z" fill="#FF0098"/>
  <path d="M9 19v26c8-2.5 16-1.5 23 3V22c-7-4.5-15-5.5-23-3z" fill="#fff"/><path d="M55 19v26c-8-2.5-16-1.5-23 3V22c7-4.5 15-5.5 23-3z" fill="#f1e8ff"/>
  <path d="M32 22v26" stroke="#c9b3ee" stroke-width="1.6"/>
  <g stroke="#FF8BD0" stroke-width="1.8" stroke-linecap="round"><path d="M14 26q7-1.5 13 1.5"/><path d="M14 31q7-1.5 13 1.5"/><path d="M14 36q7-1.5 13 1.5"/></g>
  <g stroke="#8b5cf6" stroke-width="1.8" stroke-linecap="round"><path d="M50 26q-7-1.5-13 1.5"/><path d="M50 31q-7-1.5-13 1.5"/><path d="M50 36q-7-1.5-13 1.5"/></g>
  <path d="M32 4l1.8 4.6L38 10l-4.2 1.4L32 16l-1.8-4.6L26 10l4.2-1.4z" fill="#FFE27A"/><circle cx="22" cy="11" r="1.6" fill="#fff"/><circle cx="43" cy="13" r="1.8" fill="#FF8BD0"/>''',
 'lens': '''<circle cx="27" cy="27" r="16" fill="#2D1B69" stroke="#fff" stroke-width="5"/><circle cx="27" cy="27" r="11" fill="url(#lensGlow)"/>
  <path d="M20 27l5 5 9-10" fill="none" stroke="#fff" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/>
  <path d="M39 39l13 13" stroke="#FF0098" stroke-width="8" stroke-linecap="round"/><circle cx="21" cy="19" r="3" fill="#fff" opacity=".6"/>''',
 'screen': '''<rect x="8" y="12" width="40" height="28" rx="4" fill="#1A1233" stroke="#fff" stroke-width="3"/><rect x="13" y="17" width="14" height="5" rx="2" fill="#FF8BD0"/>
  <rect x="13" y="25" width="30" height="3" rx="1.5" fill="#fff" opacity=".55"/><rect x="13" y="31" width="20" height="3" rx="1.5" fill="#fff" opacity=".35"/><rect x="4" y="42" width="48" height="5" rx="2.5" fill="#cdb4ff"/>
  <path d="M58 14L40 40" stroke="#fff" stroke-width="4" stroke-linecap="round"/><path d="M42 37c-4 1-6 5-5 9 4 0 7-2 8-6z" fill="#FF0098"/>''',
 'gear': '''<line x1="32" y1="6" x2="32" y2="14" stroke="#fff" stroke-width="3" stroke-linecap="round"/><circle cx="32" cy="6" r="3.5" fill="#FF0098"/>
  <rect x="12" y="14" width="40" height="30" rx="10" fill="#fff"/><rect x="17" y="20" width="30" height="17" rx="7" fill="#2D1B69"/>
  <circle cx="26" cy="28.5" r="3.5" fill="#FF8BD0"/><circle cx="38" cy="28.5" r="3.5" fill="#FF8BD0"/><path d="M27 34q5 3 10 0" fill="none" stroke="#FF8BD0" stroke-width="2" stroke-linecap="round"/>
  <rect x="6" y="24" width="6" height="12" rx="3" fill="#cdb4ff"/><rect x="52" y="24" width="6" height="12" rx="3" fill="#cdb4ff"/>
  <path d="M32 58c-7-5-11-8-11-12a4.5 4.5 0 0 1 11-2 4.5 4.5 0 0 1 11 2c0 4-4 7-11 12z" fill="#FF0098" transform="translate(0 -2) scale(1) "/>''',
}
# Illustrierte Ort-Symbole auf den Inseln (64 x 64)
ART.update({
 'shelf': '''<rect x="6" y="50" width="52" height="5" rx="2.5" fill="#cdb4ff"/>
  <rect x="9" y="18" width="9" height="32" rx="2" fill="#FF0098"/><rect x="10.5" y="23" width="6" height="2.2" rx="1" fill="#fff" opacity=".8"/><rect x="10.5" y="42" width="6" height="2.2" rx="1" fill="#fff" opacity=".8"/>
  <rect x="20" y="12" width="10" height="38" rx="2" fill="#fff"/><rect x="21.5" y="18" width="7" height="2.4" rx="1" fill="#8b5cf6"/><rect x="21.5" y="43" width="7" height="2.4" rx="1" fill="#8b5cf6"/>
  <rect x="32" y="20" width="8" height="30" rx="2" fill="#8b5cf6"/><rect x="33.3" y="26" width="5.4" height="2" rx="1" fill="#FF8BD0"/>
  <rect x="41" y="17" width="9" height="33" rx="2" fill="#FF8BD0" transform="rotate(12 45.5 50)"/><rect x="42.5" y="23" width="6" height="2.2" rx="1" fill="#fff" opacity=".8" transform="rotate(12 45.5 50)"/>
  <path d="M54 6l1.5 3.6L59 11l-3.5 1.2L54 16l-1.5-3.8L49 11l3.5-1.4z" fill="#FFE27A"/>''',
 'clipboard': '''<rect x="12" y="10" width="40" height="48" rx="6" fill="#fff"/><rect x="23" y="6" width="18" height="9" rx="3" fill="#FF0098"/>
  <g fill="none" stroke-linecap="round" stroke-linejoin="round"><path d="M18 25l3 3 5-6" stroke="#FF0098" stroke-width="3"/><path d="M18 36l3 3 5-6" stroke="#FF0098" stroke-width="3"/><rect x="18" y="45" width="7" height="7" rx="1.6" stroke="#c9b3ee" stroke-width="2.2"/></g>
  <rect x="30" y="24" width="16" height="3.4" rx="1.7" fill="#2D1B69" opacity=".7"/><rect x="30" y="35" width="13" height="3.4" rx="1.7" fill="#2D1B69" opacity=".7"/><rect x="30" y="47" width="15" height="3.4" rx="1.7" fill="#2D1B69" opacity=".35"/>''',
 'binoc': '''<rect x="22" y="18" width="20" height="10" rx="4" fill="#cdb4ff"/>
  <rect x="8" y="16" width="16" height="22" rx="6" fill="#fff"/><rect x="40" y="16" width="16" height="22" rx="6" fill="#fff"/>
  <circle cx="16" cy="42" r="12" fill="#2D1B69" stroke="#fff" stroke-width="4"/><circle cx="48" cy="42" r="12" fill="#2D1B69" stroke="#fff" stroke-width="4"/>
  <circle cx="16" cy="42" r="7" fill="url(#lensGlow)"/><circle cx="48" cy="42" r="7" fill="url(#lensGlow)"/><circle cx="13" cy="39" r="2.2" fill="#fff" opacity=".7"/><circle cx="45" cy="39" r="2.2" fill="#fff" opacity=".7"/>
  <path d="M32 3l1.5 3.8L37 8l-3.5 1.2L32 13l-1.5-3.8L27 8l3.5-1.2z" fill="#FFE27A"/>''',
 'shield': '''<path d="M32 5l21 8v15c0 14-9 24-21 30C20 52 11 42 11 28V13z" fill="#FF0098"/><path d="M32 11l15 5.5V28c0 10-6 18-15 23-9-5-15-13-15-23V16.5z" fill="#2D1B69"/>
  <path d="M24 31l6 6 11-12" fill="none" stroke="#fff" stroke-width="4.5" stroke-linecap="round" stroke-linejoin="round"/>
  <circle cx="52" cy="10" r="5.5" fill="#FFE27A"/><path d="M52 7v3.5" stroke="#2D1B69" stroke-width="2" stroke-linecap="round"/><circle cx="52" cy="13" r="1" fill="#2D1B69"/>''',
 'palette': '''<path d="M32 7C17 7 6 17 6 30c0 12 9 22 21 22 4 0 5-3 3-6-2-3 0-6 4-6h7c8 0 13-5 13-12C54 16 44 7 32 7z" fill="#fff"/>
  <circle cx="18" cy="27" r="4.5" fill="#FF0098"/><circle cx="26" cy="17" r="4.5" fill="#8b5cf6"/><circle cx="38" cy="16" r="4.5" fill="#FF8BD0"/><circle cx="46" cy="25" r="4.5" fill="#FFE27A"/>
  <path d="M60 30L40 54" stroke="#cdb4ff" stroke-width="4" stroke-linecap="round"/><path d="M42 51c-4 0-7 3-7 8 5 0 8-2 9-6z" fill="#FF0098"/>''',
 'toolbox': '''<path d="M24 18v-5a3 3 0 0 1 3-3h10a3 3 0 0 1 3 3v5" fill="none" stroke="#fff" stroke-width="4"/>
  <rect x="6" y="18" width="52" height="36" rx="6" fill="#8b5cf6"/><rect x="6" y="18" width="52" height="12" rx="6" fill="#FF0098"/><rect x="27" y="26" width="10" height="8" rx="2" fill="#fff"/>
  <g transform="rotate(-40 32 44)"><rect x="30" y="40" width="4" height="13" rx="2" fill="#fff"/><circle cx="32" cy="38" r="6" fill="#fff"/><rect x="29.8" y="30" width="4.4" height="7" rx="1" fill="#8b5cf6"/></g>
  <path d="M50 4l1.5 3.6L55 9l-3.5 1.2L50 14l-1.5-3.8L45 9l3.5-1.4z" fill="#FFE27A"/>''',
 'cup': '''<g fill="none" stroke="#FF8BD0" stroke-width="3" stroke-linecap="round"><path d="M22 18c-3-4 3-6 0-11"/><path d="M32 18c-3-4 3-6 0-11"/><path d="M42 18c-3-4 3-6 0-11"/></g>
  <path d="M10 24h40v12c0 11-9 19-20 19S10 47 10 36z" fill="#fff"/><path d="M50 28h4a7 7 0 0 1 0 14h-5" fill="none" stroke="#fff" stroke-width="4"/>
  <rect x="6" y="54" width="48" height="5" rx="2.5" fill="#cdb4ff"/>
  <path d="M30 45c-5-3.5-8-6-8-9a3.4 3.4 0 0 1 8-1.5 3.4 3.4 0 0 1 8 1.5c0 3-3 5.5-8 9z" fill="#FF0098"/>''',
 'bubbles': '''<path d="M6 12a6 6 0 0 1 6-6h24a6 6 0 0 1 6 6v14a6 6 0 0 1-6 6H18l-8 7v-7.5A6 6 0 0 1 6 26z" fill="#fff"/>
  <circle cx="16" cy="19" r="2.6" fill="#8b5cf6"/><circle cx="24" cy="19" r="2.6" fill="#8b5cf6"/><circle cx="32" cy="19" r="2.6" fill="#8b5cf6"/>
  <path d="M22 30a6 6 0 0 1 6-6h24a6 6 0 0 1 6 6v14a6 6 0 0 1-6 6v7l-8-7H28a6 6 0 0 1-6-6z" fill="#FF0098"/>
  <path d="M40 45c-5-3.5-8-6-8-9a3.4 3.4 0 0 1 8-1.5 3.4 3.4 0 0 1 8 1.5c0 3-3 5.5-8 9z" fill="#fff"/>''',
})
ART.update({
 'house': '''<path d="M32 8L6 30h7v24h38V30h7z" fill="#fff"/><path d="M32 8L6 30h7l19-16 19 16h7z" fill="#FF0098"/>
  <rect x="26" y="40" width="12" height="14" rx="2" fill="#2D1B69"/><circle cx="35" cy="47.5" r="1.2" fill="#FF8BD0"/>
  <path d="M32 33c-4-3-6.5-5-6.5-7.4a2.8 2.8 0 0 1 6.5-1.2 2.8 2.8 0 0 1 6.5 1.2c0 2.4-2.5 4.4-6.5 7.4z" fill="#FF0098"/>
  <rect x="44" y="12" width="6" height="11" rx="1" fill="#cdb4ff"/>''',
 'doghouse': '''<path d="M32 9L8 28v26h48V28z" fill="#8b5cf6"/><path d="M32 9L5 30l3 3 24-19 24 19 3-3z" fill="#FF0098"/>
  <path d="M22 54V40a10 10 0 0 1 20 0v14z" fill="#1A1233"/>
  <g fill="#FF8BD0"><ellipse cx="46" cy="49" rx="3.4" ry="2.8"/><circle cx="42" cy="44.5" r="1.6"/><circle cx="45" cy="42.5" r="1.6"/><circle cx="48.5" cy="42.8" r="1.6"/><circle cx="51" cy="45.2" r="1.6"/></g>
  <rect x="24" y="20" width="16" height="6" rx="3" fill="#fff"/>''',
 'guestbook': '''<rect x="12" y="8" width="40" height="50" rx="5" fill="#FF0098"/><rect x="16" y="8" width="36" height="46" rx="4" fill="#fff"/>
  <rect x="12" y="8" width="6" height="50" rx="3" fill="#c4006f"/>
  <path d="M34 34c-6-4.2-9.5-7-9.5-10.3a4 4 0 0 1 9.5-1.8 4 4 0 0 1 9.5 1.8c0 3.3-3.5 6.1-9.5 10.3z" fill="#FF0098"/>
  <rect x="24" y="40" width="20" height="3" rx="1.5" fill="#2D1B69" opacity=".5"/><rect x="27" y="46" width="14" height="3" rx="1.5" fill="#2D1B69" opacity=".3"/>
  <path d="M52 4l1.5 3.6L57 9l-3.5 1.2L52 14l-1.5-3.8L47 9l3.5-1.4z" fill="#FFE27A"/>''',
 'mailbox': '''<rect x="29" y="38" width="6" height="22" rx="2" fill="#cdb4ff"/>
  <path d="M14 18h30a12 12 0 0 1 12 12v12H14z" fill="#8b5cf6"/><path d="M14 18a12 12 0 0 0-12 12v12h24V30a12 12 0 0 0-12-12z" fill="#FF0098"/>
  <rect x="7" y="31" width="14" height="3" rx="1.5" fill="#fff" opacity=".7"/>
  <path d="M44 6v18" stroke="#fff" stroke-width="3" stroke-linecap="round"/><path d="M44 6h11l-3 4 3 4H44z" fill="#FFE27A"/>
  <rect x="30" y="22" width="18" height="12" rx="2" fill="#fff" transform="rotate(-8 39 28)"/><path d="M31 23l8 6 8-7" fill="none" stroke="#FF0098" stroke-width="2" transform="rotate(-8 39 28)"/>''',
})
ART['brain'] = '''<path d="M31 12c-3-4-9-5-13-2-4 1-7 5-7 9-3 2-5 6-4 10-2 3-2 8 1 11 0 5 4 9 9 9 2 3 6 5 10 4 2 1 3 0 4-1z" fill="#FF0098"/>
  <path d="M33 12c3-4 9-5 13-2 4 1 7 5 7 9 3 2 5 6 4 10 2 3 2 8-1 11 0 5-4 9-9 9-2 3-6 5-10 4-2 1-3 0-4-1z" fill="#cdb4ff"/>
  <path d="M32 12v41" stroke="#2D1B69" stroke-width="2" stroke-linecap="round" opacity=".55"/>
  <path d="M18 20c3 0 5 2 5 5M13 32c4-1 7 1 8 4M20 44c1-3 4-4 7-3M27 27c-2 2-2 5 0 7" stroke="#fff" stroke-width="2.4" fill="none" stroke-linecap="round" opacity=".85"/>
  <path d="M46 20c-3 0-5 2-5 5M51 32c-4-1-7 1-8 4M44 44c-1-3-4-4-7-3M37 27c2 2 2 5 0 7" stroke="#8b5cf6" stroke-width="2.4" fill="none" stroke-linecap="round"/>
  <path d="M55 4l1.5 3.6L60 9l-3.5 1.2L55 14l-1.5-3.8L50 9l3.5-1.4z" fill="#FFE27A"/>'''
PLACE_ART = {'zuhause':'house','malin':'doghouse','gaestebuch':'guestbook','briefkasten':'mailbox','bibliothek':'shelf','leseecke':'clipboard','aussicht':'binoc','wache':'shield','atelier':'palette','studio':'screen','werkstatt':'toolbox','cafe':'cup','werkstatt-helfer':'gear','treffpunkt':'bubbles','denkstube':'brain'}
ART_DEFS = '<svg width="0" height="0" style="position:absolute" aria-hidden="true"><defs><radialGradient id="lensGlow" cx="40%" cy="35%" r="70%"><stop offset="0" stop-color="#FF8BD0"/><stop offset="1" stop-color="#FF0098" stop-opacity=".35"/></radialGradient></defs></svg>'

def world_pins():
    out = [f'<li><span class="pin-start" style="--x:{START[0]/10};--y:{START[1]/5.6}"><span class="pin"><svg viewBox="0 0 24 24">{ICON["home"]}</svg></span><span class="name">Du startest hier</span></span></li>']
    for (iid, name, zeile, cx, cy, rx, ry, sd, ic) in WORLD:
        out.append(f'<li><a class="node node-art" href="#{iid}" data-fly="{iid}" style="--x:{cx/10};--y:{cy/5.6}"><span class="pin"><svg viewBox="0 0 64 64">{ART[ic]}</svg></span><span class="name"><strong>{name}</strong><small>{zeile}</small></span></a></li>')
    lst = ''.join(f'<li><a href="#{iid}" data-fly="{iid}"><span class="pin"><svg viewBox="0 0 64 64">{ART[ic]}</svg></span><span><strong>{name}</strong><small>{zeile}</small></span><span class="arr" aria-hidden="true">›</span></a></li>' for (iid, name, zeile, cx, cy, rx, ry, sd, ic) in WORLD)
    return '<ul class="nodes">'+''.join(out)+'</ul>', '<ul class="isle-list">'+lst+'</ul>'

# --- Inseln im Detail (1000 x 620) ---
ISLES = {
 'buecherinsel': dict(name='Bücherinsel', zeile='Deine Website selbst machen, mit Anleitung', seed=3, intro='Hier findest du alles, um deine Website selbst anzupacken, Schritt für Schritt und in deinem Tempo.',
   places=[('bibliothek','Die Bibliothek','book',52,38,'Die Guides','<p>Drei PDF-Guides führen dich mit Fragen und Beispielen durch Struktur und Texte. Funktioniert mit jedem Website-Baukasten.</p><ul><li><b>7 Website-Fehler erkennen</b> · 7 €</li><li><b>Eine Startseite mit Klarheit</b> · 9 €</li><li><b>Der komplette Website-Guide</b> · 47 €</li></ul>','Zu den Guides'),
           ('leseecke','Die Leseecke','check',72,62,'Der 10-Minuten-Selbstcheck','<p>Kostenlos. Klare Fragen zum Ankreuzen, und du siehst sofort, was auf deiner Website schon gut ist und wo es hakt. Dazu bekommst du Website-Impulse per Newsletter.</p>','Selbstcheck holen')]),
 'klarsicht': dict(name='Klarsicht-Insel', zeile='Feedback zu deiner Website, automatisch', seed=7, intro='Von hier oben siehst du klar, was auf deiner Website zu tun ist.',
   places=[('aussicht','Der Aussichtsturm','eye',54,36,'Website-Check · 97 €','<p>Deine Website wird automatisch analysiert. In wenigen Minuten bekommst du einen Bericht mit Noten in zehn Bereichen, konkreten Verbesserungen und Textvorschlägen.</p><ul><li>Nachher-Check inklusive</li><li>97 € Gutschein auf Website Basic</li></ul>','Website-Check starten'),
           ('wache','Die Wache','check',73,62,'Website-Wächter · 19 € im Monat','<p>Jede Woche geprüft, jeden Monat ein Bericht mit Vergleich zum Vormonat. Ist etwas kaputt, bekommst du sofort Bescheid. Monatlich kündbar.</p><p class="perk">Du hattest schon einen Website-Check? Dann bekommst du <b>30 % auf die ersten 3 Monate</b>.</p>','Wächter ansehen')]),
 'gestaltungsinsel': dict(name='Gestaltungsinsel', zeile='Deine Website gestalten lassen', seed=11, intro='Hier entsteht deine Website, die zu dir passt und klar sagt, was du anbietest und für wen.',
   places=[('atelier','Das Atelier','brush',50,42,'Website Basic · 1.990 €','<p>Deine individuell gestaltete Website mit bis zu fünf Seiten. Die Texte schreibe ich aus deinen Antworten, du musst nichts selbst formulieren.</p><p class="perk">Im Januar sind 2 Plätze frei. <a href="warteliste.html">Zur Warteliste</a></p>','Mehr zu Website Basic'),
           ('studio','Das Studio','screen',36,62,'Website Premium · 4.500 €','<p>Deine Website als eigene Welt, so wie diese hier: mit Tiefe, Bewegung und einer Bildwelt, die es nur bei dir gibt. Bis zu fünf Seiten, die Texte mache ich aus deinen Antworten.</p><p>Danach 125 € im Monat. Dafür kümmere ich mich um Hosting, Sicherheit und kleine Änderungen.</p><p class="perk">Im Januar sind 2 Plätze frei. <a href="warteliste.html">Zur Warteliste</a></p>','Mehr zu Website Premium'),
           ('werkstatt','Die Werkstatt','plus',72,32,'Erweiterungen · ab 249 €','<p>Wenn deine Website mitwachsen soll:</p><ul><li><b>Zusatzseite</b> inkl. Text und Design · 249 €</li><li><b>Online-Terminbuchung</b> · 489 €</li><li><b>Shop-Integration</b> bis 10 Produkte · 589 €</li><li><b>SEO Advanced</b> bis 5 Seiten · 589 €</li></ul>','Erweiterungen ansehen'),
           ('cafe','Das Café','cup',64,68,'Kennenlerngespräch','<p>20 Minuten, kostenlos. Wir schauen gemeinsam, was du brauchst.</p>','Termin vereinbaren')]),
 'heimatinsel': dict(name='Heimatinsel', zeile='Lerne mich kennen', seed=9, intro='Hier wohne ich. Schau dich um und lerne kennen, wer hinter TIKABI steckt.',
   places=[('zuhause','Mein Zuhause','house',50,40,'Hello, ich bin Tiffany','<p>Ich verbinde einen Blick für Gestaltung mit klaren Strukturen und verständlicher Technik. Webdesign habe ich mir selbst beigebracht, seit 2021 bin ich selbstständig.</p><p>In TIKABI steckt meine Herkunft: <b>TI</b>ffany <b>KA</b>tz aus <b>BI</b>edenkopf. Ich lebe in Hessen mit meinem Mann, meinem Sohn und unserem kleinen Hund Malin.</p>','Mehr über mich'),
           ('malin','Malins Hütte','doghouse',72,34,'Meine Bürokollegin','<p>Malin sorgt für gute Laune und dafür, dass ich regelmäßig vom Bildschirm aufstehe. Auf unseren Spaziergängen kommen mir oft die besten Ideen.</p>','Malin auf Instagram'),
           ('gaestebuch','Das Gästebuch','guestbook',38,62,'Was Kundinnen sagen','<p class="quote">„Du hilfst mir damit wirklich so sehr!“</p><p class="note">Louisa, Nutritious Heaven</p>','Projekte ansehen'),
           ('briefkasten','Der Briefkasten','mailbox',60,73,'Schreib mir','<p>Per E-Mail, WhatsApp oder Instagram. Ich antworte zügig, ganz ohne Warteschleife.</p>','Zur Kontaktseite')]),
 'helferinsel': dict(name='Helferinsel', zeile='Kleine KI-Helfer für deinen Alltag', seed=5, intro='Hier wohnen kleine Helfer, die dir Aufgaben abnehmen, die jede Woche wiederkommen.',
   places=[('werkstatt-helfer','Die Helfer-Werkstatt','gear',53,38,'So kann ein Helfer aussehen','<ul><li>Zettel und Formulare, die du nicht mehr abtippen musst</li><li>Dieselbe Info nur noch einmal eingeben, der Rest wird übertragen</li><li>Aufgaben, die jede Woche gleich ablaufen</li></ul><p>Der Preis richtet sich nach dem Tool. Du bekommst vorher ein festes Angebot.</p>','Beispiele ansehen'),
           ('denkstube','Die Denkstube','book',40,70,'Dein Business-Gehirn für Claude','<p>Ein Ordner, der dein Business kennt. Claude liest ihn vor jeder Aufgabe, schreibt in deinem Ton und lernt aus deinen Korrekturen.</p><ul><li><b>Selber einrichten</b> mit Guide und Ordnervorlage · 29 €</li><li><b>Gemeinsam einrichten</b> im Video-Termin · 249 €</li></ul>','Zum Business-Gehirn'),
           ('treffpunkt','Der Treffpunkt','chat',72,63,'Kostenloses Kennenlernen','<p>Du erzählst, was dich jede Woche Zeit kostet. Ich sage dir ehrlich, was ein Helfer übernehmen kann und was nicht.</p>','Kennenlernen vereinbaren')]),
}

def isle_svg(iid, cfg):
    cx, cy = 600, 320
    d = blob(cx, cy, 330, 215, cfg['seed'], amp=.18)
    paths = []
    pl = cfg['places']
    pts = [(p[3]*10, p[4]*6.2) for p in pl]
    runway = (790, 500)
    chain = [runway]+pts
    for a, b in zip(chain, chain[1:]):
        mx, my = (a[0]+b[0])/2, (a[1]+b[1])/2-40
        paths.append(f'<path class="trail-path" d="M{a[0]:.0f},{a[1]:.0f} Q{mx:.0f},{my:.0f} {b[0]:.0f},{b[1]:.0f}"/>')
    return f'''<svg class="isle-svg" viewBox="0 0 1000 620" aria-hidden="true">
      <path class="sea-ring" d="{d}" transform="translate({cx} {cy}) scale(1.12) translate({-cx} {-cy})"/>
      <path class="sea-ring r2" d="{d}" transform="translate({cx} {cy}) scale(1.24) translate({-cx} {-cy})"/>
      <path class="isle-land" d="{d}"/>
      {scaled(cx,cy,.8,d)}{scaled(cx,cy,.6,d)}{scaled(cx,cy,.4,d)}
      {trees(cfg['seed'], pts)}{waves(cfg['seed'])}
      {"".join(paths)}
      <g class="runway" transform="translate({runway[0]} {runway[1]}) rotate(-18)"><rect x="-70" y="-9" width="140" height="18" rx="4"/><path d="M-58 0H58" stroke-dasharray="8 8"/></g>
      <g class="landed-plane" transform="translate({runway[0]-40} {runway[1]+13}) rotate(72)">{PLANE}</g>
    </svg>'''

def trees(seed, pts):
    r = random.Random(seed*7); out = []
    for _ in range(26):
        x = r.uniform(360, 860); y = r.uniform(170, 470)
        if any(abs(x-px) < 70 and abs(y-py) < 60 for px, py in pts): continue
        if ((x-600)/300)**2+((y-320)/190)**2 > .8: continue
        out.append(f'<g class="tree" transform="translate({x:.0f} {y:.0f})"><circle r="7"/><circle cx="8" cy="3" r="5"/></g>')
    return ''.join(out)

def waves(seed):
    r = random.Random(seed*11); out = []
    for _ in range(14):
        x = r.choice([r.uniform(40, 230), r.uniform(940, 990)]) if r.random() < .5 else r.uniform(40, 990)
        y = r.choice([r.uniform(30, 90), r.uniform(560, 610)]) if x > 230 and x < 940 else r.uniform(40, 600)
        out.append(f'<path class="wave" d="M{x:.0f},{y:.0f} q8,-6 16,0 t16,0"/>')
    return ''.join(out)

def isle_pins(iid, cfg):
    out = []
    for (pid, pname, ic, x, y, title, html, cta) in cfg['places']:
        out.append(f'<li><button class="node node-art place" data-place="{iid}:{pid}" style="--x:{x};--y:{y}"><span class="pin"><svg viewBox="0 0 64 64">{ART[PLACE_ART[pid]]}</svg></span><span class="name"><strong>{pname}</strong><small>{title}</small></span></button></li>')
    return '<ul class="nodes">'+''.join(out)+'</ul>'

PLACE_LINK = {'zuhause':'ueber-mich.html','malin':'https://www.instagram.com/tikabiwebdesign/','gaestebuch':'webdesign.html#referenz-nutritious','briefkasten':'kontakt.html','bibliothek':'shop.html','leseecke':'website-check.html#selbstcheck','aussicht':'website-check.html#website-check','wache':'website-waechter.html','atelier':'webdesign.html#basic','studio':'webdesign.html#premium','werkstatt':'webdesign.html#pakete','cafe':'https://meet.brevo.com/tiffany-katz/kennenlerngesprach-webdesign','werkstatt-helfer':'ki-helfer.html','treffpunkt':'kontakt.html','denkstube':'business-gehirn.html'}
PLACES = {}
for iid, cfg in ISLES.items():
    for (pid, pname, ic, x, y, title, html, cta) in cfg['places']:
        PLACES[f'{iid}:{pid}'] = dict(ort=pname, title=title, html=html, cta=cta, href=PLACE_LINK[pid])

isle_views = ''
for iid, cfg in ISLES.items():
    isle_views += f'''
<section class="view isle-view" id="{iid}" aria-label="{cfg['name']}">
  <div class="isle-wrap">
    <div class="isle-head glass">
      <a class="back" href="#karte">← Zurück zur Weltkarte</a>
      <p class="eyebrow">Gelandet auf der</p>
      <h2>{cfg['name']}</h2>
      <p class="zeile">{cfg['zeile']}</p>
      <p class="intro">{cfg['intro']}</p>
      <p class="hint">Tipp auf einen Ort auf der Insel.</p>
    </div>
    <div class="isle-stage">{isle_svg(iid, cfg)}{isle_pins(iid, cfg)}</div>
  </div>
  <div class="clouds" aria-hidden="true"><i></i><i></i><i></i><i></i><i></i></div>
  <div class="descend" aria-hidden="true"><svg viewBox="-80 -80 160 160" width="200" height="200">{PLANE.replace('scale(1.4)','scale(5)')}</svg></div>
</section>'''

html = open(OUT + '.template').read() if False else None

TEMPLATE = r'''<!DOCTYPE html>
<html lang="de">
<head>
<meta charset="utf-8">
<!-- NICHT VON HAND BEARBEITEN: wird von _build/inselwelt.py erzeugt. Änderungen dort machen. -->
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{{TITLE}}</title>
<meta name="description" content="{{DESC}}">
<meta name="p:domain_verify" content="5758fb57194a7e2609e9ad555586eedd">
<meta name="google-site-verification" content="5LhZcGlSAefq8kenro6ZX5SdHKt6UUN-iXRevz3vAdQ">
<link rel="canonical" href="{{CANONICAL}}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="TIKABI">
<meta property="og:locale" content="de_DE">
<meta property="og:title" content="{{TITLE}}">
<meta property="og:description" content="{{DESC}}">
<meta property="og:url" content="{{CANONICAL}}">
<meta property="og:image" content="https://tikabi.de/assets/img/og-tikabi.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:image:alt" content="TIKABI: Webdesign und digitale Helfer für selbstständige Frauen">
<meta name="twitter:card" content="summary_large_image">
{{JSONLD}}
<link rel="icon" href="assets/favicon.svg" type="image/svg+xml">
<link rel="preload" href="assets/fonts/playfair-var.woff2" as="font" type="font/woff2" crossorigin>
<link rel="preload" href="assets/fonts/inter-var.woff2" as="font" type="font/woff2" crossorigin>
<meta name="theme-color" content="#1A1233">
<style>@font-face{font-family:"Inter";src:url(assets/fonts/inter-var.woff2) format("woff2");font-weight:100 900;font-style:normal;font-display:swap}
@font-face{font-family:"Playfair Display";src:url(assets/fonts/playfair-var.woff2) format("woff2");font-weight:400 900;font-style:normal;font-display:swap}
@font-face{font-family:"Playfair Display";src:url(assets/fonts/playfair-italic-var.woff2) format("woff2");font-weight:400 900;font-style:italic;font-display:swap}</style>
<style>
:root{color-scheme:dark;--pink:#FF0098;--purple:#2D1B69;--navy:#1A1233;--deep:#100B20;--surface:#231938;--text:#D8D0E5;--muted:#B8ACC9;--accent:#FF8BD0;--focus:#FFB8E2;
 --border:rgba(255,255,255,.12);--border-strong:rgba(255,255,255,.22);--glass1:rgba(255,255,255,.075);--glass2:rgba(255,255,255,.025);
 --serif:"Playfair Display",Georgia,serif;--sans:"Inter",Arial,sans-serif;--ease:cubic-bezier(.22,1,.36,1);--gutter:clamp(20px,6vw,120px)}
*{box-sizing:border-box;margin:0;padding:0}
html,body{height:100%}
body{background:var(--navy);color:var(--text);font-family:var(--sans);line-height:1.65;-webkit-font-smoothing:antialiased;overflow-x:hidden}
a{color:inherit;text-decoration:none}button{font:inherit;color:inherit}
h1,h2{font-family:var(--serif);color:#fff;font-weight:600;letter-spacing:-.025em;line-height:1.1}
.em{font-style:italic;color:var(--accent);font-weight:500}
:focus-visible{outline:2px solid var(--focus);outline-offset:4px;border-radius:8px}
canvas#space{position:fixed;inset:0;z-index:1;pointer-events:none}
.aurora{position:fixed;inset:-20%;z-index:0;pointer-events:none;background:radial-gradient(46% 40% at 20% 14%,rgba(255,0,152,.10),transparent 70%),radial-gradient(52% 46% at 84% 30%,rgba(45,27,105,.55),transparent 72%),radial-gradient(62% 55% at 50% 112%,rgba(45,27,105,.42),transparent 72%)}
header{position:fixed;top:0;left:0;right:0;z-index:40;display:flex;justify-content:space-between;align-items:center;padding:1rem var(--gutter);background:linear-gradient(to bottom,rgba(16,11,32,.8),transparent)}
.brand{font-family:var(--serif);color:#fff;font-size:1.45rem;letter-spacing:.14em}.brand span{color:var(--pink)}
.mapbtn{display:inline-flex;gap:.5rem;align-items:center;border:1px solid var(--border-strong);border-radius:999px;padding:.5rem 1rem;font-weight:600;font-size:.92rem;background:rgba(16,11,32,.5)}
.mapbtn svg{width:18px;height:18px;stroke:currentColor;fill:none;stroke-width:1.7}
.proto{position:fixed;left:50%;bottom:12px;transform:translateX(-50%);z-index:60;font-size:.72rem;letter-spacing:.08em;text-transform:uppercase;white-space:nowrap;background:rgba(16,11,32,.85);border:1px solid rgba(255,0,152,.35);color:var(--accent);padding:.3rem .8rem;border-radius:999px}
main{position:relative;z-index:2}
.view{display:none;min-height:100vh;min-height:100svh}.view.active{display:block}
.eyebrow{font-size:.75rem;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:var(--accent);display:inline-flex;gap:.7rem;align-items:center}
.eyebrow::before{content:"";width:26px;height:2px;background:var(--pink)}
.btn{display:inline-flex;align-items:center;justify-content:center;min-height:52px;padding:0 1.5rem;border-radius:12px;font-weight:700;font-size:1.1rem;cursor:pointer;border:1px solid transparent;transition:transform .28s var(--ease),background .28s,box-shadow .28s}
.btn-primary{background:var(--pink);color:#fff}.btn-primary:hover{background:#D90082;transform:translateY(-2px);box-shadow:0 8px 28px rgba(255,0,152,.25)}
.btn-secondary{background:rgba(16,11,32,.45);border-color:var(--border-strong);color:#fff}.btn-secondary:hover{border-color:var(--accent);transform:translateY(-2px)}
.glass{background:linear-gradient(125deg,var(--glass1),var(--glass2));border:1px solid var(--border);border-radius:22px;backdrop-filter:blur(16px);-webkit-backdrop-filter:blur(16px);box-shadow:inset 0 1px 0 rgba(255,255,255,.07),0 16px 48px rgba(0,0,0,.25)}

/* Kartenstil (wie das Weltkarten-Menü auf tikabi.de) */
.land{fill:rgba(45,27,105,.42);stroke:rgba(255,255,255,.2);stroke-width:1.3;stroke-dasharray:3 7}
.land.small{fill:rgba(45,27,105,.22);stroke:rgba(255,255,255,.1)}
.contour{fill:none;stroke:rgba(255,255,255,.08);stroke-width:1}
.route{fill:none;stroke:var(--pink);stroke-width:2.5;stroke-linecap:round;stroke-dasharray:1 11;opacity:0;transition:opacity .4s}
.route.on{opacity:.95}
.compass{fill:none;stroke:rgba(255,255,255,.28);stroke-width:1.2}.compass text{fill:var(--muted);font:600 12px var(--sans);letter-spacing:.1em}
.plane{filter:drop-shadow(0 0 6px var(--pink)) drop-shadow(0 0 14px rgba(255,0,152,.6))}
.world-isle .land{transition:fill .4s,stroke .4s}
.world-isle.hot .land{fill:rgba(255,0,152,.22);stroke:rgba(255,139,208,.7)}
.nodes{list-style:none;position:absolute;inset:0}
.node,.pin-start{position:absolute;left:calc(var(--x)*1%);top:calc(var(--y)*1%);transform:translate(-50%,-50%);display:block;background:none;border:0;cursor:pointer;text-align:center}
.pin-start{cursor:default}
.pin{display:grid;place-items:center;width:58px;height:58px;margin:0 auto;border-radius:50%;background:linear-gradient(140deg,#3a1a6a,var(--surface));border:1px solid var(--border-strong);box-shadow:0 10px 30px rgba(0,0,0,.35);transition:transform .28s var(--ease),border-color .28s,box-shadow .28s;position:relative}
.pin svg{width:26px;height:26px;stroke:#fff;fill:none;stroke-width:1.6;stroke-linecap:round;stroke-linejoin:round}
.node:hover .pin,.node:focus-visible .pin{transform:scale(1.12);border-color:var(--pink);box-shadow:0 0 0 6px rgba(255,0,152,.16),0 0 32px rgba(255,0,152,.45)}
.node .pin::after{content:"";position:absolute;inset:-1px;border-radius:50%;border:2px solid var(--pink);opacity:0}
.node:hover .pin::after{animation:ping 1.8s var(--ease) infinite}
@keyframes ping{from{transform:scale(1);opacity:.8}to{transform:scale(1.9);opacity:0}}
.name{position:absolute;top:calc(100% + 10px);left:50%;transform:translateX(-50%);width:max-content;max-width:220px;padding:6px 14px;border-radius:14px;background:rgba(16,11,32,.85);border:1px solid var(--border);line-height:1.3}
.name strong{display:block;font:600 1.05rem var(--serif);color:#fff}
.name small{display:block;font-size:.78rem;color:var(--text)}
.pin-start .name{font:600 .8rem var(--sans);color:var(--muted)}
.pin-start .pin{width:44px;height:44px}.pin-start .pin svg{width:20px;height:20px}

.node-art .pin{width:96px;height:96px;background:radial-gradient(circle at 35% 30%,#4a2c8f,#231938 70%);border:2px solid rgba(255,139,208,.55);box-shadow:0 0 0 6px rgba(255,0,152,.10),0 12px 34px rgba(0,0,0,.45),0 0 30px rgba(255,0,152,.25)}
.node-art .pin svg{width:70px;height:70px;stroke:none;fill:initial}
.node-art .name{top:calc(100% + 12px)}
.place.node-art .pin{width:84px;height:84px}.place.node-art .pin svg{width:60px;height:60px}
@media(max-width:900px){.node-art .pin{width:64px;height:64px}.node-art .pin svg{width:46px;height:46px}}
/* Start: Weltkugel mit Flugzeug */
.hero{min-height:100vh;display:grid;grid-template-columns:1fr 1fr;align-items:center;gap:3rem;padding:100px var(--gutter) 60px}
.hero h1,.hero h2{font-size:clamp(2.6rem,5.2vw,5rem)}
.hero .lede{margin-top:1.4rem;font-size:clamp(1.05rem,1.7vw,1.25rem);max-width:34ch}
.hero .actions{display:flex;flex-wrap:wrap;gap:1rem;margin-top:2.2rem}
.globe-box{width:min(520px,100%);justify-self:center;aspect-ratio:1;position:relative}
.globe-box svg{width:100%;height:100%;overflow:visible}
.globe-sea{fill:url(#gsea)}
.globe-lands{animation:turn 40s linear infinite}
.globe-lands .land{fill:rgba(255,139,208,.16);stroke:rgba(255,220,240,.45);stroke-width:1.4}
@keyframes turn{to{transform:translateX(-500px)}}
.globe-lands{animation-duration:70s}
.orbit-path{fill:none;stroke:rgba(255,139,208,.25);stroke-width:1;stroke-dasharray:2 8}

.start{position:relative;min-height:100vh;min-height:100svh;display:flex;flex-direction:column;align-items:center;justify-content:center;padding:80px 20px 40px}
.start-claim{position:absolute;top:92px;left:50%;transform:translateX(-50%);width:max-content;max-width:92vw;text-align:center;font:600 clamp(1.4rem,3vw,2.4rem)/1.15 var(--serif);color:#fff;letter-spacing:-.02em;z-index:3}
.globe-big{width:min(80vh,96vw);aspect-ratio:1;margin-top:10px}
.globe-big svg{width:100%;height:100%;overflow:visible}
.globe-label{font:700 15px var(--sans);fill:#fff;letter-spacing:.02em}
.sign-board{fill:url(#wood);stroke:rgba(255,139,208,.75);stroke-width:1.4;filter:drop-shadow(0 3px 6px rgba(0,0,0,.55)) drop-shadow(0 0 8px rgba(255,0,152,.25))}
.sign-post{fill:#2a1a5a;stroke:rgba(255,139,208,.5);stroke-width:1}
.grain{fill:none;stroke:rgba(255,139,208,.16);stroke-width:.9}
.nail{fill:#FF8BD0}
.globe-dot{fill:var(--pink);filter:drop-shadow(0 0 6px var(--pink))}
.go{position:absolute;z-index:5;left:50%;bottom:clamp(46px,7vh,80px);transform:translateX(-50%);width:132px;height:132px;border-radius:50%;display:grid;place-items:center;text-align:center;
  background:radial-gradient(circle at 35% 30%,#ff4db3,var(--pink) 55%,#c20074);color:#fff;font:700 1.1rem/1.15 var(--sans);box-shadow:0 0 0 8px rgba(255,0,152,.16),0 20px 60px rgba(255,0,152,.45);transition:transform .3s var(--ease)}
.go::before,.go::after{content:"";position:absolute;inset:-8px;border-radius:50%;border:2px solid rgba(255,0,152,.6);animation:ping 2.6s var(--ease) infinite}
.go::after{animation-delay:1.3s}
.go:hover{transform:translateX(-50%) scale(1.07)}
.start-sub{position:absolute;z-index:4;right:max(3vw,calc((50vw - min(80vh,96vw)/2 - min(300px,22vw)) / 2));top:50%;transform:translateY(-50%);width:min(300px,22vw);padding-left:1.1rem;border-left:2px solid var(--pink)}
.ss-lead{font:600 clamp(1.15rem,1.6vw,1.45rem)/1.3 var(--serif);color:#fff}
.ss-text{margin-top:.8rem;font-size:1rem;color:var(--text)}
.cafe-btn{display:flex;align-items:center;gap:.8rem;margin-top:1.4rem;padding:.6rem 1rem .6rem .6rem;border-radius:999px;background:rgba(16,11,32,.5);border:1px solid var(--border-strong);color:#fff;transition:border-color .28s,transform .28s var(--ease)}
.cafe-btn:hover,.cafe-btn:focus-visible{border-color:var(--accent);transform:translateY(-2px)}
.cafe-ic{flex:none;display:grid;place-items:center;width:48px;height:48px;border-radius:50%;background:radial-gradient(circle at 35% 30%,#4a2c8f,#231938 70%);border:2px solid rgba(255,139,208,.55)}.cafe-ic svg{width:32px;height:32px}
.cafe-btn strong{display:block;font-size:.95rem}.cafe-btn small{display:block;font-size:.8rem;color:var(--muted)}
.cafe-mobile{display:none}
@media(max-width:900px){.start-sub .cafe-btn{display:none}.cafe-mobile{display:flex;position:absolute;z-index:5;right:4vw;bottom:clamp(46px,7vh,80px);margin:0;flex-direction:column;gap:.3rem;padding:0;background:none;border:0;text-align:center}.cafe-mobile strong{font-size:.8rem}.cafe-mobile small{font-size:.7rem}}
@media(max-width:900px){.start-sub{top:clamp(150px,19vh,170px);right:auto;left:50%;transform:translateX(-50%);width:86vw;border:0;padding:0;text-align:center}.ss-lead{font:500 1rem/1.4 var(--sans);color:var(--text)}.ss-text{display:none}}
.guide{position:absolute;left:max(-2vw,calc(50% - min(80vh,96vw)/2 - 30vh));bottom:0;height:min(78vh,720px);width:auto;z-index:4;pointer-events:none;filter:drop-shadow(0 20px 40px rgba(0,0,0,.45))}
@media(max-width:900px){.guide{height:34vh;left:-6vw;bottom:0}}
.sr-only{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0 0 0 0);white-space:nowrap}
/* Quiz als Spiel (nur Umrisse, keine Bilder) */
.game{min-height:100vh;display:flex;flex-direction:column;padding:96px var(--gutter) 70px}
.hud{display:grid;grid-template-columns:auto 1fr auto;gap:2rem;align-items:center;margin-bottom:clamp(2rem,6vh,4rem)}
.hud-tag{display:block;font-size:.72rem;font-weight:700;letter-spacing:.2em;text-transform:uppercase;color:var(--accent)}
.hud-stage{font-family:var(--serif);font-size:1.6rem;color:#fff}
.trail{height:40px;max-width:520px;width:100%;justify-self:center}.trail svg{width:100%;height:100%;overflow:visible}
.trail .n{fill:#2C2044;stroke:rgba(255,255,255,.35);stroke-width:2}.trail .n.done{fill:var(--pink);stroke:#FFB8E2}
.skip{justify-self:end;font-size:.9rem;font-weight:600;color:var(--muted);border:1px solid var(--border);border-radius:999px;padding:.55rem 1rem}
.skip:hover{color:#fff;border-color:rgba(255,0,152,.4)}
.stage{flex:1;display:flex;flex-direction:column;justify-content:center;max-width:1100px;width:100%;margin:0 auto}
.qnum{text-align:center;font-size:.78rem;font-weight:700;letter-spacing:.2em;text-transform:uppercase;color:var(--accent)}
.stage h2{text-align:center;font-size:clamp(2rem,4.4vw,3.6rem);margin:.6rem auto 2.4rem;max-width:20ch}
.tiles{display:grid;grid-template-columns:repeat(auto-fit,minmax(220px,1fr));gap:1.2rem;perspective:1000px}
.tile{position:relative;display:flex;flex-direction:column;align-items:center;gap:1rem;padding:2rem 1.4rem 1.6rem;border-radius:24px;cursor:pointer;background:linear-gradient(160deg,rgba(255,255,255,.09),rgba(255,255,255,.02));border:1px solid var(--border);font:600 1.12rem/1.35 var(--sans);color:#fff;transition:transform .35s var(--ease),border-color .35s,box-shadow .35s;opacity:0;animation:tin .6s var(--ease) forwards}
.tile:nth-child(2){animation-delay:.08s}.tile:nth-child(3){animation-delay:.16s}
@keyframes tin{from{opacity:0;transform:translateY(40px) scale(.92)}to{opacity:1;transform:none}}
.tile:hover,.tile:focus-visible{border-color:rgba(255,0,152,.6);box-shadow:0 0 0 1px rgba(255,0,152,.35),0 20px 60px rgba(255,0,152,.22)}
.tile .pin{width:72px;height:72px}.tile .pin svg{width:32px;height:32px}
.tile .key{position:absolute;top:12px;left:14px;font-size:.72rem;font-weight:700;color:var(--muted);border:1px solid var(--border);border-radius:6px;padding:.1rem .45rem}
.tile.chosen{animation:pick .5s var(--ease) forwards}@keyframes pick{40%{transform:scale(1.06);box-shadow:0 0 60px rgba(255,0,152,.6)}100%{transform:scale(.9) translateY(-30px);opacity:0}}
.tile.gone{animation:gone .4s var(--ease) forwards}@keyframes gone{to{opacity:0;transform:translateY(20px) scale(.95)}}
.win{text-align:center}
.win .badge{display:inline-block;font-size:.75rem;font-weight:700;letter-spacing:.2em;text-transform:uppercase;color:#fff;background:var(--pink);border-radius:999px;padding:.4rem .9rem;animation:pop .6s cubic-bezier(.34,1.56,.64,1) both}
@keyframes pop{from{opacity:0;transform:scale(.3)}to{opacity:1;transform:none}}
.win h2{margin:1rem auto .3rem}.win .zeile{color:var(--accent);font-weight:600}
.win p.why{margin:1rem auto 2rem;max-width:46ch;font-size:1.1rem}
.win .actions{display:flex;flex-wrap:wrap;gap:1rem;justify-content:center}
.again{background:none;border:0;color:var(--accent);font-weight:600;text-decoration:underline;text-underline-offset:4px;cursor:pointer;margin-top:1.4rem}
.spark{position:fixed;width:8px;height:8px;border-radius:50%;pointer-events:none;z-index:70;animation:spark 1.2s ease-out forwards}
@keyframes spark{to{transform:translate(var(--dx),var(--dy)) scale(.2);opacity:0}}

/* Weltkarte */
.mapview{padding:100px var(--gutter) 60px;max-width:1300px;margin:0 auto}
.mapview .head{display:flex;justify-content:space-between;align-items:flex-end;gap:2rem;margin-bottom:1rem}
.mapview h2{font-size:clamp(2rem,4vw,3.2rem)}
.mapview .sub{max-width:40ch}
.world-stage{position:relative;aspect-ratio:1000/560;padding:0}
.isle-list{display:none}
@media(max-width:900px){
 .world-stage .nodes .name{display:none}.world-stage .node-art .pin{width:50px;height:50px;border-width:1.5px;box-shadow:0 0 0 4px rgba(255,0,152,.10),0 0 18px rgba(255,0,152,.25)}.world-stage .node-art .pin svg{width:34px;height:34px}
 .world-stage .pin-start .pin{width:32px;height:32px}.world-stage .pin-start .pin svg{width:16px;height:16px}
 .world .world-isle .land{fill:rgba(139,92,246,.42);stroke:rgba(255,139,208,.75);stroke-width:3.2;stroke-dasharray:6 8;filter:drop-shadow(0 0 10px rgba(255,0,152,.35))}
 .world .world-isle .contour{stroke:rgba(255,255,255,.22);stroke-width:2.2}
 .world .land.small{fill:rgba(139,92,246,.22);stroke:rgba(255,255,255,.25);stroke-width:2.4}
 .world .route{stroke-width:3}
 .isle-list{display:grid;gap:.7rem;list-style:none;margin-top:1.2rem}
 .isle-list a{display:flex;align-items:center;gap:.9rem;padding:.7rem 1rem .7rem .7rem;border-radius:16px;background:rgba(16,11,32,.55);border:1px solid var(--border);color:#fff}
 .isle-list a:active,.isle-list a:focus-visible{border-color:var(--accent)}
 .isle-list .pin{flex:none;margin:0;width:54px;height:54px;background:radial-gradient(circle at 35% 30%,#4a2c8f,#231938 70%);border:1.5px solid rgba(255,139,208,.55)}.isle-list .pin svg{width:38px;height:38px}
 .isle-list strong{display:block;font:600 1.05rem var(--serif)}.isle-list small{display:block;font-size:.85rem;color:var(--muted);margin-top:.15rem}
 .isle-list .arr{margin-left:auto;font-size:1.6rem;color:var(--accent)}
}

.world{position:absolute;inset:0;width:100%;height:100%;overflow:visible;transition:none}
.flight-msg{position:absolute;left:50%;top:6%;transform:translateX(-50%);padding:.45rem 1rem;border-radius:999px;background:rgba(16,11,32,.85);border:1px solid rgba(255,0,152,.4);color:#fff;font-weight:600;font-size:.9rem;opacity:0;transition:opacity .3s;pointer-events:none;white-space:nowrap}
.flight-msg.on{opacity:1}
.world-stage.flying .nodes{opacity:.25;transition:opacity .4s}

/* Wolken beim Landeanflug */
.clouds{position:fixed;inset:0;z-index:30;pointer-events:none;opacity:0}
.clouds i{position:absolute;border-radius:50%;background:radial-gradient(circle at 50% 50%,rgba(255,240,250,.9),rgba(255,200,235,.5) 40%,transparent 70%);filter:blur(18px)}
.clouds i:nth-child(1){width:70vw;height:40vh;left:-20vw;top:5vh}.clouds i:nth-child(2){width:60vw;height:36vh;right:-15vw;top:30vh}
.clouds i:nth-child(3){width:80vw;height:45vh;left:10vw;bottom:-10vh}.clouds i:nth-child(4){width:40vw;height:30vh;left:30vw;top:-5vh}.clouds i:nth-child(5){width:50vw;height:30vh;right:20vw;bottom:20vh}
.landing .clouds{animation:cloudsOut 1.8s var(--ease) forwards}
.landing .clouds i:nth-child(odd){animation:cloudL 1.8s var(--ease) forwards}.landing .clouds i:nth-child(even){animation:cloudR 1.8s var(--ease) forwards}
@keyframes cloudsOut{0%{opacity:1}70%{opacity:.8}100%{opacity:0}}
@keyframes cloudL{to{transform:translateX(-60vw) scale(1.3)}}@keyframes cloudR{to{transform:translateX(60vw) scale(1.3)}}
.cover{position:fixed;inset:0;z-index:35;pointer-events:none;opacity:0;background:radial-gradient(circle,rgba(255,230,245,.95),rgba(255,180,225,.8) 40%,rgba(26,18,51,.9));transition:opacity .5s}
.cover.on{opacity:1}

/* Insel im Detail */
.isle-view{position:relative;overflow:hidden}
.isle-wrap{position:relative;min-height:100vh;padding:80px var(--gutter) 40px;display:flex;align-items:center}
.isle-head{position:absolute;left:var(--gutter);top:120px;z-index:4;max-width:460px;padding:1.6rem 1.8rem}
.isle-head h2{font-size:clamp(2rem,3.2vw,3rem);margin-top:.5rem;overflow-wrap:anywhere;hyphens:auto}
.isle-head .zeile{color:var(--accent);font-weight:600;margin-top:.3rem}
.isle-head .intro{margin-top:1.2rem;max-width:38ch;font-size:1.1rem}
.isle-head .hint{margin-top:1.4rem;font-size:.9rem;color:var(--muted)}
.legal{position:relative;z-index:6;padding:22px var(--gutter) 70px;border-top:1px solid var(--border);display:flex;flex-wrap:wrap;gap:10px 28px;justify-content:space-between;align-items:center;font-size:.85rem;color:var(--muted);background:rgba(26,18,51,.85)}
.overview{position:relative;z-index:6;padding:clamp(36px,5vw,64px) var(--gutter) 28px;border-top:1px solid var(--border);background:rgba(16,11,32,.6)}
.overview>h2{font-size:clamp(1.4rem,2.4vw,1.9rem);margin-bottom:1.4rem}
.overview ul{list-style:none}.ov-grid{display:grid;gap:22px 32px;grid-template-columns:repeat(auto-fit,minmax(210px,1fr))}
.ov-grid h3{font:600 .75rem/1.3 var(--sans);letter-spacing:.14em;text-transform:uppercase;color:var(--accent);margin-bottom:.6rem}
.ov-grid li{margin:.35rem 0;font-size:.95rem}.ov-grid a{color:var(--text);text-decoration:none}.ov-grid a:hover,.ov-grid a:focus-visible{color:var(--accent);text-decoration:underline}
.legal nav{display:flex;flex-wrap:wrap;gap:8px 20px}.legal a{color:var(--muted)}.legal a:hover,.legal a:focus-visible{color:var(--accent)}
.back{display:inline-flex;color:var(--accent);font-weight:600;margin-bottom:1.6rem}
.isle-stage{position:relative;width:100%;max-width:1500px;margin:0 auto;aspect-ratio:1000/620}
.tree circle{fill:rgba(255,139,208,.14);stroke:rgba(255,139,208,.35);stroke-width:1}
.wave{fill:none;stroke:rgba(255,255,255,.14);stroke-width:1.2;stroke-linecap:round}
.isle-svg{position:absolute;inset:0;width:100%;height:100%;overflow:visible}
.isle-land{fill:rgba(45,27,105,.5);stroke:rgba(255,255,255,.28);stroke-width:1.6;stroke-dasharray:3 7}
.sea-ring{fill:none;stroke:rgba(255,139,208,.18);stroke-width:1;stroke-dasharray:2 9}.sea-ring.r2{stroke:rgba(255,139,208,.1)}
.trail-path{fill:none;stroke:var(--pink);stroke-width:2.2;stroke-linecap:round;stroke-dasharray:1 10;opacity:.85}
.runway rect{fill:rgba(16,11,32,.75);stroke:rgba(255,255,255,.3)}.runway path{stroke:rgba(255,255,255,.55);stroke-width:2;fill:none}
.landed-plane{opacity:0}
.landing .landed-plane{animation:showPlane .3s 1.6s forwards}@keyframes showPlane{to{opacity:1}}
.landing .isle-stage{animation:approach 2s var(--ease) both}
@keyframes approach{from{transform:scale(2.6) translateY(8%);filter:blur(6px)}60%{filter:blur(0)}to{transform:none}}
.landing .isle-head{animation:headIn 1s 1.4s var(--ease) both}@keyframes headIn{from{opacity:0;transform:translateY(20px)}to{opacity:1;transform:none}}
.landing .place{animation:pop .6s cubic-bezier(.34,1.56,.64,1) both}
.landing .place:nth-of-type(1){animation-delay:1.9s}
.landing li:nth-child(1) .place{animation-delay:1.9s}.landing li:nth-child(2) .place{animation-delay:2.05s}.landing li:nth-child(3) .place{animation-delay:2.2s}.landing li:nth-child(4) .place{animation-delay:2.35s}
.descend{position:fixed;left:50%;top:-20vh;z-index:32;pointer-events:none;opacity:0;filter:drop-shadow(0 0 20px var(--pink))}
.descend svg,.descend g{overflow:visible}
.landing .descend{animation:descend 1.8s var(--ease) forwards}
@keyframes descend{0%{opacity:1;transform:translate(-50%,0) rotate(180deg) scale(1)}100%{opacity:0;transform:translate(10vw,85vh) rotate(160deg) scale(.15)}}
/* Ort-Schild */
.sign{position:fixed;right:var(--gutter);top:50%;transform:translate(30px,-50%);z-index:45;width:min(420px,calc(100vw - 40px));padding:1.8rem;opacity:0;pointer-events:none;transition:opacity .35s,transform .45s var(--ease)}
.sign.open{opacity:1;pointer-events:auto;transform:translate(0,-50%)}
.sign.glass{background:linear-gradient(160deg,rgba(58,34,120,.96),rgba(26,18,51,.96))}
.sign-backdrop{position:fixed;inset:0;z-index:44;background:rgba(16,11,32,.55);-webkit-backdrop-filter:blur(8px);backdrop-filter:blur(8px);opacity:0;pointer-events:none;transition:opacity .35s}
.sign-backdrop.on{opacity:1;pointer-events:auto}
.sign .ort{font-size:.75rem;font-weight:700;letter-spacing:.16em;text-transform:uppercase;color:var(--accent)}
.sign h2{font-size:1.7rem;margin:.4rem 0 .8rem}
.sign ul{margin:.8rem 0 0 1.1rem;display:grid;gap:.35rem}.sign .note{color:var(--muted);font-size:.9rem;margin-top:.6rem}
.sign .btn{margin-top:1.4rem}
.sign .perk{margin-top:.9rem;padding:.7rem .9rem;border-radius:12px;background:rgba(255,0,152,.12);border:1px solid rgba(255,139,208,.4);font-size:.95rem}
.sign .perk a{color:var(--accent);font-weight:600;text-decoration:underline;text-underline-offset:3px}
.sign .close{position:absolute;top:12px;right:12px;width:38px;height:38px;border-radius:50%;border:1px solid var(--border);background:rgba(16,11,32,.6);cursor:pointer}
@media(max-width:900px){
 .hero{grid-template-columns:1fr}.isle-wrap{flex-direction:column;align-items:stretch;gap:1rem}.isle-head{position:static;max-width:none}.globe-box{order:-1;width:min(340px,86vw)}
 .hud{grid-template-columns:1fr auto}.trail{grid-column:1/-1;grid-row:2}
 .tile{flex-direction:row;text-align:left;padding:1rem}.tile .pin{width:52px;height:52px;margin:0}.tile .key{display:none}
 .name small{display:none}.pin{width:46px;height:46px}.pin svg{width:21px;height:21px}
 .mapview .head{flex-direction:column;align-items:flex-start}
 .isle-stage{width:175%;max-width:none;margin-left:-55%;margin-top:.5rem}
 .place.node-art .pin{width:60px;height:60px}.place.node-art .pin svg{width:42px;height:42px}.place .name strong{font-size:.85rem}
 .isle-head{padding:1.2rem 1.3rem}.isle-head .intro{font-size:1rem;margin-top:.8rem}.isle-head .hint{margin-top:.8rem}.back{margin-bottom:1rem}
 .sign{left:20px;right:20px;top:auto;bottom:60px;transform:translateY(30px);width:auto}.sign.open{transform:none}
}
@media(prefers-reduced-motion:reduce){*,*::before,*::after{animation:none!important;transition:none!important}.landed-plane{opacity:1}}
</style>
<!-- Besucherstatistik ohne Cookies (Plausible, EU) -->
<script async src="https://plausible.io/js/pa-SaSNJ0xigScApTa8ZY53y.js"></script>
<script>window.plausible=window.plausible||function(){(plausible.q=plausible.q||[]).push(arguments)},plausible.init=plausible.init||function(i){plausible.o=i||{}};plausible.init()</script>
</head>
<body>
ART_DEFS_HERE
<canvas id="space" aria-hidden="true"></canvas><div class="aurora" aria-hidden="true"></div>
<header><a class="brand" href="#start">TIKABI<span>.</span></a><a class="mapbtn" href="#karte"><svg viewBox="0 0 24 24" stroke-linecap="round" stroke-linejoin="round"><path d="M9 4L3 6v14l6-2 6 2 6-2V4l-6 2-6-2zM9 4v14M15 6v14"/></svg>Weltkarte</a></header>
<div class="cover" id="cover"></div>
<main>
<section class="view" id="start">
  <div class="start">
    <p class="start-claim">Dein Business. <span class="em">Dein nächster Schritt.</span></p>
    <div class="globe-big" aria-hidden="true">
      <svg viewBox="-70 -70 640 640">
        <defs>
          <radialGradient id="gsea" cx="38%" cy="32%" r="70%"><stop offset="0" stop-color="#4a2c8f"/><stop offset=".45" stop-color="#2D1B69"/><stop offset="1" stop-color="#120b2a"/></radialGradient>
          <linearGradient id="wood" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#4a2c8f"/><stop offset=".55" stop-color="#2D1B69"/><stop offset="1" stop-color="#1f1348"/></linearGradient>
          <clipPath id="gclip"><circle cx="250" cy="250" r="230"/></clipPath>
          <radialGradient id="gshade" cx="35%" cy="30%" r="75%"><stop offset=".5" stop-color="#000" stop-opacity="0"/><stop offset="1" stop-color="#000" stop-opacity=".6"/></radialGradient>
        </defs>
        <circle cx="250" cy="250" r="268" fill="rgba(255,0,152,.07)"/>
        <circle class="globe-sea" cx="250" cy="250" r="230"/>
        <g clip-path="url(#gclip)"><g class="globe-lands">GLOBE_LANDS</g>
          <g fill="none" stroke="rgba(255,255,255,.07)"><ellipse cx="250" cy="250" rx="230" ry="80"/><ellipse cx="250" cy="250" rx="230" ry="160"/><ellipse cx="250" cy="250" rx="80" ry="230"/><ellipse cx="250" cy="250" rx="160" ry="230"/></g></g>
        <circle cx="250" cy="250" r="230" fill="url(#gshade)" pointer-events="none"/>
        <path id="orbit" class="orbit-path" d="M-40,250 A290,100 -14 1,0 540,250 A290,100 -14 1,0 -40,250"/>
        <g class="plane">PLANE<animateMotion dur="14s" repeatCount="indefinite" rotate="auto"><mpath href="#orbit"/></animateMotion></g>
      </svg>
    </div>
    <div class="start-sub"><p class="ss-lead">Webdesign und kleine digitale Helfer für selbstständige Frauen.</p><p class="ss-text">Finde in drei Etappen heraus, welche Insel gerade zu dir und deinem Business passt.</p><a class="cafe-btn" href="https://meet.brevo.com/tiffany-katz/kennenlerngesprach-webdesign" target="_blank" rel="noopener"><span class="cafe-ic"><svg viewBox="0 0 64 64">CAFE_ART</svg></span><span><strong>Lieber erst kennenlernen?</strong><small>Ab ins Café: 20 Minuten, kostenlos</small></span></a></div>
    <a class="cafe-btn cafe-mobile" href="https://meet.brevo.com/tiffany-katz/kennenlerngesprach-webdesign" target="_blank" rel="noopener" aria-label="Kennenlerngespräch vereinbaren, 20 Minuten, kostenlos"><span class="cafe-ic"><svg viewBox="0 0 64 64">CAFE_ART</svg></span><span><strong>Café</strong><small>Kennenlernen</small></span></a>
    <img class="guide" src="assets/img/figur-zeigt.webp" width="733" height="1100" alt="Tiffany als Illustration, sie zeigt auf die Weltkugel">
    <a class="go" href="#quiz" aria-label="Reise starten: Finde in drei Etappen deine Insel"><span>Reise<br>starten</span></a>
    <h1 class="sr-only">TIKABI: Websites und kleine digitale Helfer für selbstständige Frauen</h1>
  </div>
</section>

<section class="view" id="quiz">
  <div class="game" aria-live="polite">
    <div class="hud"><div><span class="hud-tag">Deine Reise</span><span class="hud-stage" id="hudStage">Etappe 1</span></div><div class="trail" id="trail" aria-hidden="true"></div><a class="skip" href="#karte">Überspringen ✕</a></div>
    <div class="stage" id="quizBody"></div>
  </div>
</section>

<section class="view" id="karte">
  <div class="mapview">
    <div class="head"><div><p class="eyebrow">Wohin soll die Reise gehen?</p><h2 style="margin-top:.6rem">Die TIKABI-<span class="em">Weltkarte</span></h2></div><p class="sub">Tipp auf eine Insel. Das Flugzeug bringt dich hin.</p></div>
    <div class="world-stage glass" id="worldStage">WORLD_SVG WORLD_PINS<div class="flight-msg" id="flightMsg"></div></div>
    ISLE_LIST
  </div>
</section>
ISLE_VIEWS
</main>
OVERVIEW
<footer class="legal">
  <nav aria-label="Rechtliche Links"><a href="impressum.html">Impressum</a><a href="datenschutz.html">Datenschutz</a><a href="agb.html">AGB</a><a href="widerruf.html">Widerrufsbelehrung</a><a href="rueckerstattung.html">Rückerstattung</a><a href="versand.html">Versandrichtlinien</a><a href="kontakt.html">Kontakt</a></nav>
  <p>© 2026 TIKABI · <a href="mailto:hello@tikabi.de">hello@tikabi.de</a></p>
</footer>
<div class="sign-backdrop" id="signBackdrop" aria-hidden="true"></div>
<aside class="sign glass" id="sign" aria-live="polite" role="dialog" aria-label="Ort auf der Insel"><button class="close" id="signClose" aria-label="Schild schließen">✕</button><p class="ort" id="signOrt"></p><h2 id="signTitle"></h2><div id="signBody"></div><a class="btn btn-primary" id="signCta" href="index.html">Weiter</a></aside>

<script>
(function(){
"use strict";
var reduce=matchMedia("(prefers-reduced-motion: reduce)").matches;
/* Lichtpunkte */
var c=document.getElementById("space"),x=c.getContext("2d"),W,H,cx,cy,DPR=Math.min(devicePixelRatio||1,2),N=innerWidth<640?110:220,S=[];
function rs(){W=innerWidth;H=innerHeight;cx=W/2;cy=H/2;c.width=W*DPR;c.height=H*DPR;x.setTransform(DPR,0,0,DPR,0,0);}
function sp(s,f){s.x=Math.random()*2-1;s.y=Math.random()*2-1;s.z=f?1:.05+Math.random()*.95;var r=Math.random();s.c=r<.7?"255,255,255":(r<.9?"255,139,208":"255,0,152");}
for(var i=0;i<N;i++){var s={};sp(s);S.push(s);}rs();addEventListener("resize",rs);
(function d(){x.clearRect(0,0,W,H);var f=Math.min(W,H)*.6;for(var i=0;i<N;i++){var s=S[i];if(!reduce)s.z-=.0008;if(s.z<=.02)sp(s,1);var sx=cx+s.x/s.z*f,sy=cy+s.y/s.z*f;if(sx<-20||sx>W+20||sy<-20||sy>H+20){if(!reduce)sp(s,1);continue;}var k=1-s.z;x.beginPath();x.fillStyle="rgba("+s.c+","+Math.min(.95,.12+k*.85).toFixed(3)+")";x.arc(sx,sy,Math.max(.5,k*2.6),0,6.283);x.fill();}requestAnimationFrame(d);})();

var PLACES=PLACES_JSON, ISLES=ISLES_JSON;
var ICON=ICON_JSON;
/* Quiz */
var QS={start:{t:"Wobei wünschst du dir gerade Unterstützung?",o:[["website","Bei meiner Website","screen"],["alltag","Bei Aufgaben in meinem Arbeitsalltag","gear"]]},
 hat:{t:"Hast du schon eine Website?",o:[["ja","Ja","check"],["alt","Ja, aber sie ist in die Jahre gekommen","eye"],["nein","Noch nicht","plus"]]},
 wie:{t:"Wie gehst du am liebsten vor?",o:[["selbst","Ich mache es selbst","book"],["wissen","Ich will wissen, was zu tun ist","lens"],["abgeben","Ich gebe es lieber ab","brush"]]},
 nervt:{t:"Was kostet dich im Alltag am meisten Zeit?",o:[["zettel","Zettel und Formulare abtippen","doc"],["doppelt","Dieselben Infos an mehreren Stellen pflegen","screen"],["woche","Aufgaben, die jede Woche gleich ablaufen","gear"]]}};
var WHY={buecherinsel:"Du packst gern selbst an. Auf der Bücherinsel findest du Guides, die dich Schritt für Schritt durch Struktur und Texte führen.",klarsicht:"Du willst wissen, wo du stehst. Auf der Klarsicht-Insel bekommst du einen klaren Bericht, was auf deiner Website zu tun ist.",gestaltungsinsel:"Du gibst lieber ab. Auf der Gestaltungsinsel entsteht eine Website, die zu dir passt.",
 zettel:"Zettel und Formulare abtippen kostet Zeit und bringt Fehler. Auf der Helferinsel findest du kleine Helfer, bei denen du alles nur noch einmal eingibst.",doppelt:"Dieselben Infos an mehreren Stellen zu pflegen nervt. Auf der Helferinsel übernehmen kleine Helfer das Übertragen.",woche:"Aufgaben, die jede Woche gleich ablaufen, kann oft ein kleiner Helfer übernehmen. Auf der Helferinsel schauen wir, welche das bei dir sind."};
var A={},order=[],body=document.getElementById("quizBody"),trail=document.getElementById("trail"),hud=document.getElementById("hudStage");
function path(){return A.start==="alltag"?["start","nervt"]:["start","hat","wie"];}
function pick(){if(A.start==="alltag")return"helferinsel";if(A.wie==="selbst")return"buecherinsel";if(A.hat==="nein"||A.wie==="abgeben")return"gestaltungsinsel";return"klarsicht";}
function drawTrail(n,done){var h='<svg viewBox="0 0 100 40" preserveAspectRatio="none"><path d="M4 20H96" stroke="#FF8BD0" stroke-opacity=".5" stroke-dasharray="1.5 2.5" vector-effect="non-scaling-stroke"/>';for(var i=0;i<=n;i++){var px=4+i*92/n;h+='<circle class="n'+(i<done?" done":"")+'" cx="'+px+'" cy="20" r="'+(i===n?5:3.5)+'" vector-effect="non-scaling-stroke"/>';}trail.innerHTML=h+'</svg>';}
function sparks(el){var r=el.getBoundingClientRect();for(var i=0;i<20;i++){var d=document.createElement("span");d.className="spark";var a=Math.random()*6.28,dist=80+Math.random()*150;d.style.left=(r.left+r.width/2)+"px";d.style.top=(r.top+r.height/2)+"px";d.style.setProperty("--dx",Math.cos(a)*dist+"px");d.style.setProperty("--dy",Math.sin(a)*dist+"px");d.style.background=i%3?"#FF8BD0":"#fff";document.body.appendChild(d);setTimeout(function(q){return function(){q.remove();};}(d),1300);}}
function pinIcon(k){return'<span class="pin"><svg viewBox="0 0 24 24">'+ICON[k]+'</svg></span>';}
function renderQ(){var p=path(),done=order.length;drawTrail(p.length,done);
 if(done===p.length){var id=pick(),r=ISLES[id],why=id==="helferinsel"?WHY[A.nervt]:WHY[id];hud.textContent="Ziel gefunden";
  body.innerHTML='<div class="win"><span class="badge">Ziel gefunden</span><h2>Die '+r.name+'</h2><p class="zeile">'+r.zeile+'</p><p class="why">'+why+'</p><div class="actions"><button class="btn btn-primary" id="goFly">Losfliegen</button><a class="btn btn-secondary" href="#karte">Weltkarte ansehen</a></div><button class="again" id="again">Nochmal spielen</button></div>';
  document.getElementById("goFly").onclick=function(){flyTo(id);};document.getElementById("again").onclick=function(){A={};order=[];renderQ();};
  if(!reduce)sparks(body.querySelector(".badge"));return;}
 var key=p[done],q=QS[key];hud.textContent="Etappe "+(done+1)+" von "+p.length;
 body.innerHTML='<p class="qnum">Etappe '+(done+1)+'</p><h2>'+q.t+'</h2><div class="tiles">'+q.o.map(function(o,i){return'<button class="tile" data-v="'+o[0]+'"><span class="key">'+(i+1)+'</span>'+pinIcon(o[2])+'<span>'+o[1]+'</span></button>';}).join("")+'</div>';
 var tiles=[].slice.call(body.querySelectorAll(".tile"));
 tiles.forEach(function(b){b.addEventListener("mousemove",function(e){if(reduce)return;var r=b.getBoundingClientRect();b.style.transform="rotateY("+(((e.clientX-r.left)/r.width-.5)*14)+"deg) rotateX("+(-((e.clientY-r.top)/r.height-.5)*14)+"deg)";});b.addEventListener("mouseleave",function(){b.style.transform="";});
  b.onclick=function(){if(b.classList.contains("chosen"))return;A[key]=b.getAttribute("data-v");order.push(key);b.style.transform="";b.classList.add("chosen");tiles.forEach(function(t){if(t!==b)t.classList.add("gone");});if(!reduce)sparks(b);setTimeout(renderQ,reduce?0:520);};});}
addEventListener("keydown",function(e){if(!document.getElementById("quiz").classList.contains("active"))return;var n=parseInt(e.key,10);if(n>0){var t=body.querySelectorAll(".tile")[n-1];if(t)t.click();}});

/* Flug über die Weltkarte */
var world=document.getElementById("worldSvg"),plane=document.getElementById("plane"),stage=document.getElementById("worldStage"),msg=document.getElementById("flightMsg"),cover=document.getElementById("cover"),flying=false;
function anim(dur,fn,done){var t0=performance.now();(function f(t){var p=Math.min(1,(t-t0)/dur);fn(p);if(p<1)requestAnimationFrame(f);else if(done)done();})(t0);}
function ease(p){return p<.5?2*p*p:1-Math.pow(-2*p+2,2)/2;}
function flyTo(id){if(flying)return;if(reduce){location.hash=id;return;}flying=true;
 if(location.hash!=="#karte"){location.hash="karte";setTimeout(function(){doFly(id);},450);}else doFly(id);}
function doFly(id){var route=document.getElementById("route-"+id),len=route.getTotalLength(),isle=world.querySelector('[data-isle="'+id+'"]');
 [].forEach.call(world.querySelectorAll(".route"),function(r){r.classList.remove("on");});route.classList.add("on");stage.classList.add("flying");
 msg.textContent="Flug zur "+ISLES[id].name;msg.classList.add("on");
 anim(2600,function(p){var e=ease(p),pt=route.getPointAtLength(e*len),pt2=route.getPointAtLength(Math.min(len,e*len+1));
   var ang=Math.atan2(pt2.y-pt.y,pt2.x-pt.x)*180/Math.PI+90;plane.setAttribute("transform","translate("+pt.x+" "+pt.y+") rotate("+ang+") scale("+(1+Math.sin(p*Math.PI)*.35)+")");
   if(p>.8)isle.classList.add("hot");},
 function(){var b=isle.getBBox(),vx=0,vy=0,vw=1000,vh=560,tw=b.width*1.3,th=tw*.56,tx=b.x+b.width/2-tw/2,ty=b.y+b.height/2-th/2;
   cover.classList.add("on");
   anim(1100,function(p){var e=ease(p);world.setAttribute("viewBox",(vx+(tx-vx)*e)+" "+(vy+(ty-vy)*e)+" "+(vw+(tw-vw)*e)+" "+(vh+(th-vh)*e));},
   function(){location.hash=id;setTimeout(function(){cover.classList.remove("on");world.setAttribute("viewBox","0 0 1000 560");plane.setAttribute("transform","translate(START_X START_Y)");
     route.classList.remove("on");stage.classList.remove("flying");msg.classList.remove("on");isle.classList.remove("hot");flying=false;},120);});});}
[].forEach.call(document.querySelectorAll("[data-fly]"),function(a){a.addEventListener("click",function(e){e.preventDefault();flyTo(a.getAttribute("data-fly"));});});

/* Orte auf der Insel */
var sign=document.getElementById("sign"),bd=document.getElementById("signBackdrop");function closeSign(){sign.classList.remove("open");bd.classList.remove("on");}bd.onclick=closeSign;addEventListener("keydown",function(e){if(e.key==="Escape")closeSign();});
function openPlace(k){var p=PLACES[k];document.getElementById("signOrt").textContent=p.ort;document.getElementById("signTitle").textContent=p.title;document.getElementById("signBody").innerHTML=p.html;var cta=document.getElementById("signCta");cta.textContent=p.cta;cta.href=p.href;if(/^https?:/.test(p.href)){cta.target="_blank";cta.rel="noopener"}else{cta.removeAttribute("target");cta.removeAttribute("rel")}sign.classList.add("open");bd.classList.add("on");}
[].forEach.call(document.querySelectorAll("[data-place]"),function(b){b.addEventListener("click",function(){openPlace(b.getAttribute("data-place"));});});
document.getElementById("signClose").onclick=closeSign;

/* Ansichten */
var views=[].slice.call(document.querySelectorAll(".view"));
function show(){var id=(location.hash||"#start").slice(1),t=document.getElementById(id);if(!t||!t.classList.contains("view"))t=document.getElementById("start");
 views.forEach(function(v){v.classList.toggle("active",v===t);v.classList.remove("landing");});closeSign();
 if(t.id==="quiz"&&!order.length)renderQ();
 if(t.classList.contains("isle-view")&&!reduce){void t.offsetWidth;t.classList.add("landing");}
 scrollTo(0,0);}
addEventListener("hashchange",show);renderQ();show();
})();
</script>
</body>
</html>'''

globe = ''
GL = [(110, 190, 78, 46, 3, 'Bücherinsel'), (300, 120, 66, 38, 7, 'Klarsicht-Insel'), (250, 310, 105, 60, 11, 'Gestaltungsinsel'), (420, 250, 60, 36, 5, 'Helferinsel'), (150, 390, 56, 30, 9, 'Heimatinsel')]
for (gx, gy, rx, ry, sd, nm) in GL:
    d = blob(gx, gy, rx, ry, sd)
    for off in (0, 500):
        lines = {'Bücherinsel': ('Bücher-', 'insel'), 'Klarsicht-Insel': ('Klarsicht-', 'Insel'), 'Gestaltungsinsel': ('Gestaltungs-', 'insel'), 'Helferinsel': ('Helfer-', 'insel'), 'Heimatinsel': ('Heimat-', 'insel')}[nm]
        w = max(len(l) for l in lines)*9.6+26; h = 46; rot = (-3, 2.5, -2, 3, -2.5)[GL.index((gx, gy, rx, ry, sd, nm))]
        x0 = gx-w/2; y0 = gy-h-34
        grain = ''.join(f'<path class="grain" d="M{x0+5:.1f},{y0+8+i*10:.1f} q{w*.3:.1f},{(-1.5 if i%2 else 1.5)} {w-10:.1f},0"/>' for i in range(4))
        txt = f'<text class="globe-label" x="{gx}" y="{y0+20}" text-anchor="middle">{lines[0]}<tspan x="{gx}" dy="17">{lines[1]}</tspan></text>'
        globe += (f'<g transform="translate({off} 0)"><path class="land" d="{d}"/>'
                  f'<g transform="rotate({rot} {gx} {gy})"><rect class="sign-post" x="{gx-3.5}" y="{y0+h-4}" width="7" height="{gy-y0-h+4}" rx="1.5"/>'
                  f'<rect class="sign-board" x="{x0:.1f}" y="{y0}" width="{w:.1f}" height="{h}" rx="6"/>{grain}'
                  f'<circle class="nail" cx="{x0+7:.1f}" cy="{y0+7}" r="1.8"/><circle class="nail" cx="{x0+w-7:.1f}" cy="{y0+7}" r="1.8"/>'
                  f'{txt}</g></g>')
for (gx, gy, rx, ry, sd) in [(40, 330, 26, 14, 52), (470, 400, 34, 18, 53)]:
    d = blob(gx, gy, rx, ry, sd)
    globe += f'<path class="land" d="{d}"/><path class="land" d="{d}" transform="translate(500 0)"/>'

def overview():
    cols = ''
    for iid, cfg in ISLES.items():
        items = ''.join(f'<li><a href="{PLACE_LINK[pid]}"' + (' target="_blank" rel="noopener"' if PLACE_LINK[pid].startswith('http') else '') + f'>{title}</a></li>'
                        for (pid, pname, ic, x, y, title, html, cta) in cfg['places'])
        cols += f'<div><h3>{cfg["name"]}</h3><ul>{items}</ul></div>'
    cols += '<div><h3>Mehr entdecken</h3><ul><li><a href="ratgeber.html">Ratgeber für deine Website</a></li><li><a href="konzepte.html">Was ist mit KI möglich?</a></li><li><a href="warteliste.html">Warteliste Januar</a></li></ul></div>'
    return f'<nav class="overview" aria-labelledby="ov-title"><h2 id="ov-title">Alles auf einen Blick</h2><div class="ov-grid">{cols}</div></nav>'

FRONT = '''---
file: index.html
title: TIKABI | Webdesign & digitale Helfer für selbstständige Frauen
description: Webdesign und kleine digitale Helfer für selbstständige Frauen. Reise durch die TIKABI-Inselwelt und finde heraus, welcher Weg gerade zu dir und deinem Business passt.
page: home
layout: eigen
---
'''

page = (TEMPLATE.replace('OVERVIEW', overview()).replace('GLOBE_LANDS', globe).replace('PLANE', PLANE)
        .replace('WORLD_SVG', world_svg()).replace('WORLD_PINS', world_pins()[0]).replace('ISLE_LIST', world_pins()[1]).replace('ISLE_VIEWS', isle_views)
        .replace('PLACES_JSON', json.dumps(PLACES, ensure_ascii=False))
        .replace('ISLES_JSON', json.dumps({k: {'name': v['name'], 'zeile': v['zeile']} for k, v in ISLES.items()}, ensure_ascii=False))
        .replace('ICON_JSON', json.dumps(ICON))
        .replace('CAFE_ART', ART['cup']).replace('ART_DEFS_HERE', ART_DEFS).replace('START_X', str(START[0])).replace('START_Y', str(START[1])))
open(OUT, 'w').write(FRONT + page)
print('geschrieben', len(page))
