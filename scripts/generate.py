"""
Builds the SVG assets for my GitHub profile.

Design notes:
- Paper + ink + one signal color. No gradients, no glow.
- Motion only where it means something: a receipt that prints,
  an underline that gets drawn, a ticker that keeps moving.

Run: python3 scripts/generate.py
"""
from pathlib import Path

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

PAPER = "#f3efe6"
INK = "#141414"
SIGNAL = "#ff4f1a"
FADED = "#8a857a"

GROTESK = "'Helvetica Neue',Helvetica,Arial,sans-serif"
SERIF = "Georgia,'Times New Roman',serif"
MONO = "'IBM Plex Mono','SFMono-Regular',Menlo,Consolas,monospace"

CALM = "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }"


def save(name, svg):
    (OUT / name).write_text(svg.strip() + "\n", encoding="utf-8")
    print("assets/" + name)


def grain(id_="grain"):
    # subtle paper texture so the card doesn't feel like a flat digital block
    return (f'<filter id="{id_}"><feTurbulence type="fractalNoise" baseFrequency="0.9" numOctaves="2" seed="7"/>'
            '<feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  0 0 0 0.06 0"/>'
            '<feComposite in2="SourceGraphic" operator="in"/></filter>')


# --------------------------------------------------------------------------
def header():
    W, H = 900, 420
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Natan Souza. I build websites and small web systems for businesses that want to look good online.">
  <title>Natan Souza, web developer</title>
  <defs>{grain()}</defs>
  <style>
    .draw {{ stroke-dasharray: 420; stroke-dashoffset: 420; animation: draw 1.4s .8s cubic-bezier(.6,0,.2,1) forwards; }}
    @keyframes draw {{ to {{ stroke-dashoffset: 0; }} }}
    .blink {{ animation: blink 1.1s steps(1) infinite; }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
    {CALM}
  </style>
  <rect width="{W}" height="{H}" fill="{PAPER}"/>
  <rect width="{W}" height="{H}" fill="{PAPER}" filter="url(#grain)"/>

  <!-- top rule -->
  <g font-family="{MONO}" font-size="12" fill="{INK}" letter-spacing="1">
    <text x="48" y="48">NATAN SOUZA</text>
    <text x="300" y="48">WEB DEVELOPER</text>
    <text x="560" y="48">BRAZIL / UTC-4</text>
    <text x="852" y="48" text-anchor="end">N&#186; 001</text>
  </g>
  <line x1="48" x2="852" y1="62" y2="62" stroke="{INK}"/>

  <!-- name -->
  <text x="42" y="196" font-family="{GROTESK}" font-size="128" font-weight="800" fill="{INK}" letter-spacing="-6">Natan</text>
  <text x="42" y="306" font-family="{GROTESK}" font-size="128" font-weight="800" fill="{INK}" letter-spacing="-6">Souza<tspan fill="{SIGNAL}">.</tspan></text>

  <!-- intro, right column -->
  <g font-family="{SERIF}" font-size="21" fill="{INK}">
    <text x="560" y="134">I build websites and small</text>
    <text x="560" y="162">web systems for businesses</text>
    <text x="560" y="190">that want to</text>
    <text x="560" y="218"><tspan font-style="italic">look good</tspan> online, and</text>
    <text x="560" y="246">actually get customers</text>
    <text x="560" y="274">from it.</text>
  </g>
  <path class="draw" d="M558 226 C 584 232, 620 222, 650 229" fill="none" stroke="{SIGNAL}" stroke-width="3" stroke-linecap="round"/>

  <!-- bottom rule -->
  <line x1="48" x2="852" y1="352" y2="352" stroke="{INK}"/>
  <g font-family="{MONO}" font-size="12" fill="{INK}" letter-spacing="1">
    <rect x="48" y="372" width="9" height="9" fill="{SIGNAL}" class="blink"/>
    <text x="66" y="381">TAKING NEW PROJECTS</text>
    <text x="852" y="381" text-anchor="end" fill="{FADED}">REACT / PHP / PYTHON / MYSQL</text>
  </g>
</svg>"""


# --------------------------------------------------------------------------
def ticker():
    W, H = 900, 54
    words = ["WEBSITES", "LANDING PAGES", "WEB SYSTEMS", "REDESIGNS", "BOOKING FORMS", "ADMIN PANELS"]
    chunk = "".join(f'<tspan>{w}</tspan><tspan fill="{SIGNAL}">  *  </tspan>' for w in words)
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Websites, landing pages, web systems, redesigns, booking forms, admin panels">
  <style>
    .run {{ animation: run 28s linear infinite; }}
    @keyframes run {{ to {{ transform: translateX(-50%); }} }}
    {CALM}
  </style>
  <rect width="{W}" height="{H}" fill="{INK}"/>
  <g class="run">
    <text y="34" font-family="{GROTESK}" font-size="20" font-weight="700" fill="{PAPER}" letter-spacing="1" xml:space="preserve">{chunk}{chunk}{chunk}{chunk}</text>
  </g>
</svg>"""


# --------------------------------------------------------------------------
def receipt():
    W, H = 900, 590
    rx, rw = 300, 300  # receipt column
    rows = [
        ("Custom design", "incl."),
        ("Up to 5 pages", "incl."),
        ("Works on phones", "incl."),
        ("Contact form", "incl."),
        ("Google Maps", "incl."),
        ("Basic SEO setup", "incl."),
        ("1 round of changes", "incl."),
        ("Delivery", "~2 weeks"),
    ]
    lines, y = [], 150
    for label, val in rows:
        dots = "." * 40
        lines.append(f'<text x="{rx + 24}" y="{y}">{label}</text>'
                     f'<text x="{rx + rw - 24}" y="{y}" text-anchor="end">{val}</text>'
                     f'<text x="{rx + 24 + len(label) * 7.8 + 6}" y="{y}" fill="{FADED}" clip-path="url(#dotclip{y})">{dots}</text>'
                     f'<clipPath id="dotclip{y}"><rect x="{rx + 24 + len(label) * 7.8 + 4}" y="{y - 12}" width="{rw - 48 - len(label) * 7.8 - len(val) * 7.8 - 14}" height="16"/></clipPath>')
        y += 24
    bars = []
    bx = rx + 40
    pattern = [2, 1, 3, 1, 1, 2, 1, 3, 2, 1, 1, 2, 3, 1, 2, 1, 1, 3, 1, 2, 2, 1, 3, 1, 1, 2, 1, 2, 3, 1, 1, 2]
    for i, w in enumerate(pattern):
        if i % 2 == 0:
            bars.append(f'<rect x="{bx}" y="{y + 118}" width="{w * 2}" height="40"/>')
        bx += w * 2 + 2
    paper_h = y + 200
    zig = "".join(f"l7.5 10 l7.5 -10 " for _ in range(rw // 15))
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Pricing: business website package from 500 US dollars, 50 percent upfront and 50 percent on delivery">
  <title>Pricing</title>
  <defs>
    {grain()}
    <clipPath id="slot"><rect x="0" y="62" width="{W}" height="{H}"/></clipPath>
  </defs>
  <style>
    .print {{ animation: print 3.2s .3s cubic-bezier(.3,.1,.3,1) both; }}
    @keyframes print {{ from {{ transform: translateY(-{paper_h}px); }} to {{ transform: translateY(0); }} }}
    {CALM}
  </style>
  <rect width="{W}" height="{H}" fill="#e7e2d6"/>
  <text x="48" y="44" font-family="{MONO}" font-size="12" letter-spacing="1" fill="{INK}">03 / PRICING</text>
  <!-- printer slot -->
  <rect x="{rx - 30}" y="50" width="{rw + 60}" height="14" rx="7" fill="{INK}"/>

  <g clip-path="url(#slot)">
    <g class="print">
      <path d="M{rx} 56 h{rw} V{paper_h} {zig.replace('l7.5 10 l7.5 -10', 'l-7.5 10 l-7.5 -10')} Z" fill="#fbfaf6"/>
      <path d="M{rx} 56 h{rw} V{paper_h} {zig.replace('l7.5 10 l7.5 -10', 'l-7.5 10 l-7.5 -10')} Z" filter="url(#grain)"/>
      <g font-family="{MONO}" font-size="13" fill="{INK}">
        <text x="{rx + rw / 2}" y="96" text-anchor="middle" font-weight="700" letter-spacing="2">WEBSITE PACKAGE</text>
        <text x="{rx + rw / 2}" y="116" text-anchor="middle" fill="{FADED}" font-size="11">for small businesses</text>
        <line x1="{rx + 24}" x2="{rx + rw - 24}" y1="128" y2="128" stroke="{INK}" stroke-dasharray="4 4"/>
        {"".join(lines)}
        <line x1="{rx + 24}" x2="{rx + rw - 24}" y1="{y - 6}" y2="{y - 6}" stroke="{INK}" stroke-dasharray="4 4"/>
        <text x="{rx + 24}" y="{y + 24}" font-weight="700" font-size="15">FROM</text>
        <text x="{rx + rw - 24}" y="{y + 26}" text-anchor="end" font-weight="700" font-size="24">USD 500</text>
        <text x="{rx + 24}" y="{y + 54}" fill="{FADED}" font-size="11">50% upfront / 50% on delivery</text>
        <text x="{rx + 24}" y="{y + 72}" fill="{FADED}" font-size="11">Domain and hosting not included</text>
        <text x="{rx + 24}" y="{y + 100}" font-size="11">work.natansouza@gmail.com</text>
        <g fill="{INK}">{"".join(bars)}</g>
        <text x="{rx + rw / 2}" y="{y + 178}" text-anchor="middle" font-size="11" letter-spacing="2">THANK YOU</text>
      </g>
    </g>
  </g>

  <g font-family="{SERIF}" font-size="17" fill="{INK}">
    <text x="48" y="140">One clear price.</text>
    <text x="48" y="164" font-style="italic">No hourly surprises.</text>
  </g>
  <g font-family="{MONO}" font-size="11" fill="{FADED}">
    <text x="852" y="140" text-anchor="end">Need something bigger?</text>
    <text x="852" y="158" text-anchor="end">Web systems are quoted</text>
    <text x="852" y="176" text-anchor="end">per project.</text>
  </g>
</svg>"""


if __name__ == "__main__":
    save("header.svg", header())
    save("ticker.svg", ticker())
    save("receipt.svg", receipt())
