#!/usr/bin/env python3
"""Baut die drei Olli-Rechtstexte für tikabi.de aus den Texten der App (projektstart/src/legal/*.md).
So steht auf der Website immer dieselbe Fassung wie in der App. Danach build.py laufen lassen."""
import html, pathlib, re

HIER = pathlib.Path(__file__).resolve().parent
QUELLE = HIER.parent.parent / "projektstart" / "src" / "legal"
TD = "border:1px solid rgba(255,255,255,.2);padding:6px 8px;vertical-align:top"
TH = "border:1px solid rgba(255,255,255,.25);padding:6px 8px;text-align:left"
SEITEN = {
    "agb": ("agb-software.html", "AGB für die Software Olli | TIKABI", "Nutzungsbedingungen (AGB) für die Software Olli von TIKABI Webdesign.",
            "Allgemeine Geschäftsbedingungen (AGB) für die Software „Olli“"),
    "avv": ("avv.html", "Vertrag zur Auftragsverarbeitung | TIKABI", "Vertrag zur Auftragsverarbeitung (Art. 28 DSGVO) für die Software Olli von TIKABI Webdesign.",
            "Vertrag zur Auftragsverarbeitung"),
    "datenschutz": ("datenschutz-software.html", "Datenschutz für die Software Olli | TIKABI", "Datenschutzerklärung für die Software Olli von TIKABI Webdesign.",
                    "Datenschutzerklärung für die Software „Olli“"),
}


def inline(t):
    t = html.escape(t, quote=False)
    t = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", t)
    t = re.sub(r"(?<!\*)\*([^*]+)\*(?!\*)", r"<em>\1</em>", t)
    t = re.sub(r"https?://[^\s<)]+[^\s<).,]", lambda m: f'<a href="{m[0]}">{m[0]}</a>', t)
    return re.sub(r"[\w.]+@tikabi\.de", lambda m: f'<a href="mailto:{m[0]}">{m[0]}</a>', t)


def koerper(md):
    teile, h1 = [], 0
    for block in re.split(r"\n\s*\n", md.strip()):
        zeilen = block.split("\n")
        while zeilen and re.match(r"#{1,3} ", zeilen[0]):
            stufe, text = zeilen.pop(0).split(" ", 1)
            if len(stufe) == 1:
                h1 += 1
                if h1 > 1:
                    teile.append(f'<h2 style="margin-top:2.2em">{inline(text)}</h2>')
            else:
                teile.append(f"<h{len(stufe)}>{inline(text)}</h{len(stufe)}>")
        if not zeilen or zeilen == ["---"]:
            continue
        if zeilen[0].startswith("|"):
            r = [[c.strip() for c in z.strip().strip("|").split("|")] for z in zeilen]
            kopf = "".join(f'<th style="{TH}">{inline(c)}</th>' for c in r[0])
            rest = "".join("<tr>" + "".join(f'<td style="{TD}">{inline(c)}</td>' for c in z) + "</tr>" for z in r[2:])
            teile.append(f'<div style="overflow-x:auto"><table style="border-collapse:collapse;width:100%;font-size:.92em"><thead><tr>{kopf}</tr></thead><tbody>{rest}</tbody></table></div>')
        elif all(z.startswith("- ") for z in zeilen):
            teile.append("<ul>" + "".join(f"<li>{inline(z[2:])}</li>" for z in zeilen) + "</ul>")
        else:
            teile.append("<p>" + "<br>".join(inline(z) for z in zeilen) + "</p>")
    return "\n      ".join(teile)


for name, (datei, titel, beschreibung, h1) in SEITEN.items():
    md = (QUELLE / f"{name}.md").read_text()
    if re.search(r"\[[^\]]+\]|ENTWURF", md):
        raise SystemExit(f"{name}.md hat noch offene Stellen")
    (HIER / "pages" / datei).write_text(f"""---
file: {datei}
title: {titel}
description: {beschreibung}
page: legal
world: calm
---
<main id="main">
<section class="page-hero" data-stop="Rechtliches" aria-labelledby="page-title" style="padding-bottom:clamp(8px,2vw,24px)">
  <div class="wrap">
    <p class="eyebrow">Rechtliches</p>
    <h1 id="page-title" style="font-size:clamp(2rem,4.4vw,3.6rem);hyphens:auto;overflow-wrap:break-word">{h1}</h1>
  </div>
</section>
<section class="section" style="padding-top:clamp(16px,2vw,32px)">
  <div class="wrap">
    <div class="legal glass pad">
      {koerper(md)}
    </div>
  </div>
</section>
</main>
""")
    print(datei)
