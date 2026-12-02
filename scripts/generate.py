"""
Generates every animated SVG used in the profile README.

All assets are self-hosted, dependency-free SVG files that use CSS keyframes
and SMIL animations, so they render directly on GitHub without external services.

Usage: python3 scripts/generate.py
"""
from pathlib import Path
from html import escape

OUT = Path(__file__).resolve().parent.parent / "assets"
OUT.mkdir(exist_ok=True)

MONO = "'JetBrains Mono','SFMono-Regular',Consolas,'Liberation Mono',Menlo,monospace"
SANS = "-apple-system,'Segoe UI','Inter',Helvetica,Arial,sans-serif"

# Shared palette
BG = "#070b17"
CYAN, VIOLET, PINK, GREEN, AMBER = "#38bdf8", "#a78bfa", "#f472b6", "#4ade80", "#fbbf24"
LIME = "#c6f432"  # matches the green bug in the avatar
TEXT, MUTED, BORDER = "#e2e8f0", "#64748b", "#1e293b"

REDUCED_MOTION = "@media (prefers-reduced-motion: reduce) { * { animation: none !important; } }"


def gradient(id_, stops=(CYAN, VIOLET, PINK), moving=True):
    s = "".join(
        f'<stop offset="{int(i / (len(stops) - 1) * 100)}%" stop-color="{c}"/>'
        for i, c in enumerate(stops)
    )
    move = (
        '<animateTransform attributeName="gradientTransform" type="translate" '
        'values="-1 0;1 0;-1 0" dur="10s" repeatCount="indefinite"/>'
        if moving else ""
    )
    return (
        f'<linearGradient id="{id_}" x1="0" y1="0" x2="1" y2="0" spreadMethod="reflect">'
        f"{s}{move}</linearGradient>"
    )


def line_gradient(id_, x1=0, x2=900):
    """Gradients on zero-height lines need userSpaceOnUse, otherwise they render nothing."""
    return (f'<linearGradient id="{id_}" gradientUnits="userSpaceOnUse" x1="{x1}" y1="0" x2="{x2}" y2="0">'
            f'<stop offset="0%" stop-color="{CYAN}"/><stop offset="50%" stop-color="{VIOLET}"/>'
            f'<stop offset="100%" stop-color="{PINK}"/></linearGradient>')


def timeline(start, end, total, hold_to=1.0, out=None):
    """keyTimes helper for looping reveal: hidden -> shown between start/end -> hidden at `out`."""
    a, b = start / total, end / total
    if out is None:
        return f'values="0;0;1;1" keyTimes="0;{a:.4f};{b:.4f};1"'
    o = out / total
    return f'values="0;0;1;1;0" keyTimes="0;{a:.4f};{b:.4f};{o:.4f};1"'


def write(name, svg):
    (OUT / name).write_text(svg.strip() + "\n", encoding="utf-8")
    print(f"wrote assets/{name}")


# ---------------------------------------------------------------------------
# 1. Hero: aurora background, perspective grid, glowing name, typed roles
# ---------------------------------------------------------------------------
def hero():
    W, H, HORIZON = 900, 380, 250
    roles = [
        "Full Stack Web Developer",
        "I build websites that sell",
        "React . PHP . Python . MySQL",
        "Available for remote work",
    ]
    per, total = 4, 4 * len(roles)

    typed = []
    for i, role in enumerate(roles):
        w = len(role) * 13.25 + 4
        t0, t1, t2 = i * per, i * per + 1.4, i * per + per - 0.3
        typed.append(f"""
      <clipPath id="role{i}"><rect x="62" y="196" height="40" width="0">
        <animate attributeName="width" dur="{total}s" repeatCount="indefinite"
          values="0;0;{w:.0f};{w:.0f};0;0" keyTimes="0;{t0/total:.4f};{t1/total:.4f};{t2/total:.4f};{(t2+0.25)/total:.4f};1"/>
      </rect></clipPath>
      <text x="62" y="224" clip-path="url(#role{i})" font-family="{MONO}" font-size="22" fill="{TEXT}">{escape(role)}</text>""")

    # Perspective floor
    vx = W / 2
    verticals = "".join(
        f'<line x1="{vx}" y1="{HORIZON}" x2="{vx + k * 90}" y2="{H}" />' for k in range(-12, 13)
    )
    horizontals = "".join(f"""
      <line x1="0" x2="{W}" y1="{HORIZON}" y2="{HORIZON}">
        <animate attributeName="y1" values="{HORIZON};{H}" dur="4s" begin="-{k * 0.8}s" repeatCount="indefinite" calcMode="spline" keySplines="0.6 0 1 1" keyTimes="0;1"/>
        <animate attributeName="y2" values="{HORIZON};{H}" dur="4s" begin="-{k * 0.8}s" repeatCount="indefinite" calcMode="spline" keySplines="0.6 0 1 1" keyTimes="0;1"/>
      </line>""" for k in range(5))

    glyphs = [("&lt;/&gt;", 560, 70, 22, CYAN, 7), ("{ }", 600, 200, 18, VIOLET, 9),
              ("=&gt;", 862, 230, 18, PINK, 8), ("( )", 868, 60, 16, CYAN, 11),
              ("#", 540, 150, 20, AMBER, 10), (";", 610, 120, 22, GREEN, 6)]
    floating = "".join(
        f'<text x="{x}" y="{y}" font-family="{MONO}" font-size="{s}" fill="{c}" opacity="0.55" '
        f'style="animation: drift {d}s ease-in-out {-i}s infinite">{g}</text>'
        for i, (g, x, y, s, c, d) in enumerate(glyphs)
    )

    import random, base64
    AX, AY, AR = 742, 150, 96
    # GitHub does not load external images inside an SVG, so the photo is embedded as base64.
    from io import BytesIO
    from PIL import Image
    buf = BytesIO()
    Image.open(OUT / "avatar.jpg").convert("RGB").resize((420, 420), Image.LANCZOS).save(buf, "JPEG", quality=84)
    AVATAR = base64.b64encode(buf.getvalue()).decode()
    rnd = random.Random(42)
    stars = "".join(
        f'<circle class="star" cx="{rnd.randint(10, W - 10)}" cy="{rnd.randint(8, HORIZON - 10)}" r="{rnd.choice([0.8, 1, 1.3, 1.6])}" '
        f'fill="#fff" style="animation-delay:-{rnd.random() * 3:.2f}s;animation-duration:{2 + rnd.random() * 3:.1f}s"/>'
        for _ in range(70))
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Natan Souza, Full Stack Web Developer">
  <title>Natan Souza - Full Stack Web Developer</title>
  <defs>
    {gradient("name")}
    {line_gradient("hline")}
    <linearGradient id="fade" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{BG}" stop-opacity="1"/><stop offset="100%" stop-color="{BG}" stop-opacity="0"/>
    </linearGradient>
    <filter id="blur" x="-50%" y="-50%" width="200%" height="200%"><feGaussianBlur stdDeviation="60"/></filter>
    <filter id="glow" x="-20%" y="-50%" width="140%" height="200%"><feGaussianBlur stdDeviation="10"/></filter>
    <clipPath id="frame"><rect width="{W}" height="{H}" rx="20"/></clipPath>
    <clipPath id="gl1"><rect x="0" y="100" width="900" height="12"><animate attributeName="y" values="100;128;92;140;110;100" dur="3s" repeatCount="indefinite" calcMode="discrete"/></rect></clipPath>
    <clipPath id="gl2"><rect x="0" y="120" width="900" height="9"><animate attributeName="y" values="132;96;118;104;138;132" dur="2.6s" repeatCount="indefinite" calcMode="discrete"/></rect></clipPath>
    <clipPath id="avatarClip"><circle cx="{AX}" cy="{AY}" r="{AR}"/></clipPath>
    <linearGradient id="ring" x1="0" y1="0" x2="1" y2="1"><stop offset="0%" stop-color="{LIME}"/><stop offset="50%" stop-color="{VIOLET}"/><stop offset="100%" stop-color="{CYAN}"/></linearGradient>
    <clipPath id="floor"><rect y="{HORIZON}" width="{W}" height="{H - HORIZON}"/></clipPath>
  </defs>
  <style>
    @keyframes drift {{ 0%,100% {{ transform: translate(0,0); }} 50% {{ transform: translate(-10px,-14px); }} }}
    @keyframes pulse {{ 0% {{ r: 4; opacity: .9; }} 100% {{ r: 14; opacity: 0; }} }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
    @keyframes rise {{ from {{ opacity: 0; transform: translateY(14px); }} to {{ opacity: 1; transform: none; }} }}
    .rise {{ animation: rise .9s cubic-bezier(.2,.8,.2,1) both; }}
    .ring {{ animation: pulse 1.8s ease-out infinite; }}
    .cursor {{ animation: blink 1s step-end infinite; }}
    .g1 {{ animation: g1 3s steps(1) infinite; }} .g2 {{ animation: g2 2.6s steps(1) infinite; }}
    @keyframes g1 {{ 0%,86%,100% {{ opacity: 0; transform: none; }} 88% {{ opacity: .9; transform: translate(-5px,0); }} 92% {{ opacity: .9; transform: translate(4px,0); }} 95% {{ opacity: .9; transform: translate(-2px,0); }} }}
    @keyframes g2 {{ 0%,80%,100% {{ opacity: 0; transform: none; }} 82% {{ opacity: .9; transform: translate(6px,0); }} 87% {{ opacity: .9; transform: translate(-4px,0); }} }}
    .star {{ animation: tw 3s ease-in-out infinite; }}
    @keyframes tw {{ 0%,100% {{ opacity: .15; }} 50% {{ opacity: .9; }} }}
    {REDUCED_MOTION}
  </style>
  <g clip-path="url(#frame)">
    <rect width="{W}" height="{H}" fill="{BG}"/>

    <!-- aurora -->
    <g filter="url(#blur)" opacity="0.55">
      <circle cx="200" cy="90" r="140" fill="{CYAN}">
        <animateTransform attributeName="transform" type="translate" values="0 0;120 40;0 0" dur="16s" repeatCount="indefinite"/>
      </circle>
      <circle cx="650" cy="60" r="150" fill="{VIOLET}">
        <animateTransform attributeName="transform" type="translate" values="0 0;-140 50;0 0" dur="18s" repeatCount="indefinite"/>
      </circle>
      <circle cx="480" cy="200" r="110" fill="{PINK}" opacity="0.7">
        <animateTransform attributeName="transform" type="translate" values="0 0;80 -60;0 0" dur="14s" repeatCount="indefinite"/>
      </circle>
    </g>
    <rect width="{W}" height="{H}" fill="{BG}" opacity="0.35"/>
    {stars}

    <!-- perspective grid -->
    <g clip-path="url(#floor)" stroke="{VIOLET}" stroke-opacity="0.35" stroke-width="1">
      {verticals}{horizontals}
    </g>
    <rect y="{HORIZON}" width="{W}" height="60" fill="url(#fade)"/>
    <line x1="0" x2="{W}" y1="{HORIZON}" y2="{HORIZON}" stroke="url(#hline)" stroke-width="1.5" opacity="0.8"/>

    {floating}

    <!-- avatar with spinning ring -->
    <g class="rise" style="animation-delay:.25s">
      <circle cx="{AX}" cy="{AY}" r="{AR + 26}" fill="{VIOLET}" opacity="0.25" filter="url(#glow)">
        <animate attributeName="opacity" values="0.15;0.4;0.15" dur="4s" repeatCount="indefinite"/>
      </circle>
      <circle cx="{AX}" cy="{AY}" r="{AR + 12}" fill="none" stroke="url(#ring)" stroke-width="4" stroke-dasharray="60 18 8 18" stroke-linecap="round">
        <animateTransform attributeName="transform" type="rotate" from="0 {AX} {AY}" to="360 {AX} {AY}" dur="12s" repeatCount="indefinite"/>
      </circle>
      <circle cx="{AX}" cy="{AY}" r="{AR + 22}" fill="none" stroke="{LIME}" stroke-width="1.5" stroke-dasharray="2 10" opacity="0.7">
        <animateTransform attributeName="transform" type="rotate" from="360 {AX} {AY}" to="0 {AX} {AY}" dur="20s" repeatCount="indefinite"/>
      </circle>
      <image href="data:image/jpeg;base64,{AVATAR}" x="{AX - AR}" y="{AY - AR}" width="{AR * 2}" height="{AR * 2}" clip-path="url(#avatarClip)" preserveAspectRatio="xMidYMid slice"/>
      <circle cx="{AX}" cy="{AY}" r="{AR}" fill="none" stroke="{BG}" stroke-width="3"/>
      <!-- little pixel sparks echoing the bug in the photo -->
      <rect x="{AX + AR - 4}" y="{AY - AR + 8}" width="8" height="8" fill="{LIME}"><animate attributeName="opacity" values="0;1;0" dur="1.6s" repeatCount="indefinite"/></rect>
      <rect x="{AX + AR + 14}" y="{AY - AR + 30}" width="6" height="6" fill="{VIOLET}"><animate attributeName="opacity" values="1;0;1" dur="2.2s" repeatCount="indefinite"/></rect>
      <rect x="{AX - AR - 18}" y="{AY + AR - 30}" width="6" height="6" fill="{LIME}"><animate attributeName="opacity" values="0;1;0" dur="1.9s" begin="-.6s" repeatCount="indefinite"/></rect>
    </g>

    <!-- availability pill -->
    <g class="rise">
      <rect x="62" y="40" width="190" height="30" rx="15" fill="#0f172a" stroke="{BORDER}"/>
      <circle class="ring" cx="82" cy="55" r="4" fill="none" stroke="{GREEN}" stroke-width="2"/>
      <circle cx="82" cy="55" r="4" fill="{GREEN}"/>
      <text x="96" y="60" font-family="{SANS}" font-size="13" font-weight="600" fill="{TEXT}">Available for projects</text>
    </g>

    <!-- name -->
    <g class="rise" style="animation-delay:.15s">
      <text x="58" y="150" font-family="{SANS}" font-size="68" font-weight="800" fill="url(#name)" filter="url(#glow)" opacity="0.6">Natan Souza</text>
      <text x="58" y="150" font-family="{SANS}" font-size="68" font-weight="800" fill="url(#name)" letter-spacing="-1">Natan Souza</text>
      <text x="58" y="150" font-family="{SANS}" font-size="68" font-weight="800" fill="{CYAN}" letter-spacing="-1" class="g1" clip-path="url(#gl1)" opacity=".9">Natan Souza</text>
      <text x="58" y="150" font-family="{SANS}" font-size="68" font-weight="800" fill="{PINK}" letter-spacing="-1" class="g2" clip-path="url(#gl2)" opacity=".9">Natan Souza</text>
    </g>

    <!-- typed roles -->
    <g class="rise" style="animation-delay:.3s">
      <text x="40" y="224" font-family="{MONO}" font-size="22" fill="{CYAN}">&gt;</text>
      {"".join(typed)}
    </g>

    <text x="62" y="{H - 30}" font-family="{MONO}" font-size="13" fill="{MUTED}" class="rise" style="animation-delay:.5s">// Brazil . UTC-4 . English-speaking clients worldwide</text>
  </g>
  <rect x="0.5" y="0.5" width="{W - 1}" height="{H - 1}" rx="20" fill="none" stroke="{BORDER}"/>
</svg>"""


# ---------------------------------------------------------------------------
# 2. Code editor typing a component, live preview building next to it
# ---------------------------------------------------------------------------
def editor():
    W, H, total = 900, 420, 16
    C = {"k": VIOLET, "f": CYAN, "t": PINK, "s": GREEN, "p": TEXT, "a": AMBER, "c": MUTED}
    lines = [
        [("k", "export default function "), ("f", "Hero"), ("p", "() {")],
        [("k", "  return "), ("p", "(")],
        [("p", "    <"), ("t", "section "), ("a", "className"), ("p", "="), ("s", '"hero"'), ("p", ">")],
        [("p", "      <"), ("t", "nav"), ("p", " />")],
        [("p", "      <"), ("t", "h1"), ("p", ">Your business, online.</"), ("t", "h1"), ("p", ">")],
        [("p", "      <"), ("t", "p"), ("p", ">Fast. Modern. Mobile-first.</"), ("t", "p"), ("p", ">")],
        [("p", "      <"), ("t", "Button"), ("p", ">Get a quote</"), ("t", "Button"), ("p", ">")],
        [("p", "    </"), ("t", "section"), ("p", ">")],
        [("p", "  );")],
        [("p", "}")],
    ]
    char_w, x0, y0, lh = 8.4, 58, 92, 26
    out_at = total - 1.2
    code, t = [], 0.6
    reveal_time = {}
    for i, parts in enumerate(lines):
        text = "".join(s for _, s in parts)
        dur = max(0.25, len(text) * 0.028)
        w = len(text) * char_w + 6
        y = y0 + i * lh
        spans = "".join(f'<tspan fill="{C[k]}">{escape(s)}</tspan>' for k, s in parts)
        code.append(f"""
      <text x="26" y="{y}" font-family="{MONO}" font-size="13" fill="{MUTED}" text-anchor="end" dx="12">{i + 1}</text>
      <clipPath id="ln{i}"><rect x="{x0}" y="{y - 18}" height="{lh}" width="0">
        <animate attributeName="width" dur="{total}s" repeatCount="indefinite"
          values="0;0;{w:.0f};{w:.0f};0" keyTimes="0;{t/total:.4f};{(t+dur)/total:.4f};{out_at/total:.4f};1"/>
      </rect></clipPath>
      <text x="{x0}" y="{y}" font-family="{MONO}" font-size="14" xml:space="preserve" clip-path="url(#ln{i})">{spans}</text>""")
        reveal_time[i] = t + dur
        t += dur + 0.18

    def appear(at, extra=""):
        return f'<animate attributeName="opacity" dur="{total}s" repeatCount="indefinite" {timeline(at, at + 0.35, total, out=out_at)}/>{extra}'

    # preview pane (browser mockup) built in sync with the code
    px, py, pw, ph = 500, 60, 370, 330
    deploy_at = t + 0.4
    preview = f"""
    <g>
      <rect x="{px}" y="{py}" width="{pw}" height="{ph}" rx="12" fill="#0b1222" stroke="{BORDER}"/>
      <rect x="{px + 14}" y="{py + 12}" width="{pw - 28}" height="22" rx="11" fill="#111a2e"/>
      <text x="{px + 30}" y="{py + 27}" font-family="{MONO}" font-size="11" fill="{MUTED}">https://your-business.com</text>
      <circle cx="{px + pw - 30}" cy="{py + 23}" r="4" fill="{GREEN}" opacity="0">{appear(deploy_at)}</circle>

      <g opacity="0">{appear(reveal_time[2])}
        <rect x="{px + 14}" y="{py + 46}" width="{pw - 28}" height="{ph - 60}" rx="10" fill="url(#heroBg)"/>
      </g>
      <g opacity="0">{appear(reveal_time[3])}
        <rect x="{px + 30}" y="{py + 62}" width="54" height="10" rx="5" fill="{TEXT}" opacity="0.9"/>
        <rect x="{px + pw - 150}" y="{py + 64}" width="30" height="6" rx="3" fill="{MUTED}"/>
        <rect x="{px + pw - 110}" y="{py + 64}" width="30" height="6" rx="3" fill="{MUTED}"/>
        <rect x="{px + pw - 70}" y="{py + 64}" width="30" height="6" rx="3" fill="{MUTED}"/>
      </g>
      <g opacity="0">{appear(reveal_time[4])}
        <text x="{px + 30}" y="{py + 140}" font-family="{SANS}" font-size="28" font-weight="800" fill="{TEXT}">Your business,</text>
        <text x="{px + 30}" y="{py + 174}" font-family="{SANS}" font-size="28" font-weight="800" fill="url(#name)">online.</text>
      </g>
      <g opacity="0">{appear(reveal_time[5])}
        <text x="{px + 30}" y="{py + 204}" font-family="{SANS}" font-size="14" fill="{MUTED}">Fast. Modern. Mobile-first.</text>
      </g>
      <g opacity="0">{appear(reveal_time[6])}
        <rect x="{px + 30}" y="{py + 226}" width="124" height="38" rx="19" fill="url(#name)"/>
        <rect x="{px + 30}" y="{py + 226}" width="124" height="38" rx="19" fill="none" stroke="{VIOLET}" stroke-width="2">
          <animate attributeName="stroke-opacity" values="0.8;0;0.8" dur="1.6s" repeatCount="indefinite"/>
        </rect>
        <text x="{px + 92}" y="{py + 250}" text-anchor="middle" font-family="{SANS}" font-size="14" font-weight="700" fill="#0b1020">Get a quote</text>
      </g>
      <!-- deploy toast -->
      <g opacity="0">{appear(deploy_at)}
        <rect x="{px + pw - 200}" y="{py + ph - 50}" width="186" height="34" rx="8" fill="#052e1a" stroke="{GREEN}" stroke-opacity="0.6"/>
        <path d="M{px + pw - 186} {py + ph - 33} l5 5 l9 -10" stroke="{GREEN}" stroke-width="2.4" fill="none" stroke-linecap="round" stroke-linejoin="round"/>
        <text x="{px + pw - 164}" y="{py + ph - 28}" font-family="{SANS}" font-size="13" font-weight="600" fill="{GREEN}">Deployed to production</text>
      </g>
    </g>"""

    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Animated code editor building a website with a live preview">
  <title>From code to a live website</title>
  <defs>
    {gradient("name", moving=False)}
    <linearGradient id="heroBg" x1="0" y1="0" x2="1" y2="1">
      <stop offset="0%" stop-color="#1e1b4b"/><stop offset="100%" stop-color="#0c4a6e"/>
    </linearGradient>
  </defs>
  <style>{REDUCED_MOTION}</style>
  <rect width="{W}" height="{H}" rx="16" fill="#0d1117" stroke="#30363d"/>
  <path d="M0 16 a16 16 0 0 1 16 -16 h{W - 32} a16 16 0 0 1 16 16 v24 h-{W} z" fill="#161b22"/>
  <circle cx="22" cy="20" r="6" fill="#ff5f57"/><circle cx="42" cy="20" r="6" fill="#febc2e"/><circle cx="62" cy="20" r="6" fill="#28c840"/>
  <rect x="90" y="8" width="96" height="32" fill="#0d1117"/>
  <text x="104" y="29" font-family="{MONO}" font-size="12" fill="{TEXT}">Hero.jsx</text>
  <rect x="90" y="38" width="96" height="2" fill="{CYAN}"/>
  <text x="{W - 24}" y="29" text-anchor="end" font-family="{MONO}" font-size="12" fill="{MUTED}">npm run dev  .  localhost:3000</text>
  <line x1="480" y1="40" x2="480" y2="{H}" stroke="#30363d"/>
  {"".join(code)}
  {preview}
</svg>"""


# ---------------------------------------------------------------------------
# 3. Services: four cards with self-drawing icons
# ---------------------------------------------------------------------------
def services():
    W, H = 900, 250
    cards = [
        ("Business Website", "Up to 5 pages, mobile-friendly,", "contact form, Maps, basic SEO", CYAN,
         "M-22 -16 h44 v32 h-44 z M-22 -8 h44 M-16 -12 h2 M-10 -12 h2 M-14 0 h20 M-14 7 h12"),
        ("Landing Page", "One page built to convert", "visitors into customers", VIOLET,
         "M0 -20 a20 20 0 1 0 0.01 0 M0 -11 a11 11 0 1 0 0.01 0 M0 -3 a3 3 0 1 0 0.01 0"),
        ("Web System", "Booking, registration,", "dashboards and admin panels", PINK,
         "M-20 18 h40 M-14 18 v-14 M-4 18 v-26 M6 18 v-18 M16 18 v-30"),
        ("Redesign", "A fresh, fast, modern look", "for an outdated website", AMBER,
         "M16 -8 a18 18 0 1 0 2 12 M16 -8 v-10 M16 -8 h-10"),
    ]
    cw, gap = 216, 12
    out = []
    for i, (title, l1, l2, color, icon) in enumerate(cards):
        x = i * (cw + gap)
        d = i * 0.35
        out.append(f"""
  <g class="card" style="animation-delay:{d}s">
    <rect x="{x + 1}" y="1" width="{cw - 2}" height="{H - 2}" rx="16" fill="#0b1020" stroke="url(#border{i})" stroke-width="1.5"/>
    <linearGradient id="border{i}" x1="0" y1="0" x2="1" y2="1" spreadMethod="reflect">
      <stop offset="0%" stop-color="{color}" stop-opacity="0.9"/><stop offset="50%" stop-color="{BORDER}"/><stop offset="100%" stop-color="{color}" stop-opacity="0.4"/>
      <animateTransform attributeName="gradientTransform" type="rotate" values="0 .5 .5;360 .5 .5" dur="{8 + i}s" repeatCount="indefinite"/>
    </linearGradient>
    <circle cx="{x + 52}" cy="64" r="34" fill="{color}" fill-opacity="0.08"/>
    <path transform="translate({x + 52} 64)" d="{icon}" fill="none" stroke="{color}" stroke-width="2.6"
      stroke-linecap="round" stroke-linejoin="round" pathLength="100" class="draw" style="animation-delay:{d + .3}s"/>
    <text x="{x + 22}" y="136" font-family="{SANS}" font-size="18" font-weight="700" fill="{TEXT}">{title}</text>
    <text x="{x + 22}" y="164" font-family="{SANS}" font-size="12.5" fill="{MUTED}">{l1}</text>
    <text x="{x + 22}" y="183" font-family="{SANS}" font-size="12.5" fill="{MUTED}">{l2}</text>
    <rect x="{x + 22}" y="208" width="44" height="4" rx="2" fill="{color}">
      <animate attributeName="width" values="44;{cw - 44};44" dur="{5 + i}s" repeatCount="indefinite"/>
    </rect>
  </g>""")
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Services: business websites, landing pages, web systems and redesigns">
  <title>What I can build for you</title>
  <style>
    .card {{ animation: up .8s cubic-bezier(.2,.8,.2,1) both; }}
    @keyframes up {{ from {{ opacity: 0; transform: translateY(16px); }} to {{ opacity: 1; transform: none; }} }}
    .draw {{ stroke-dasharray: 100; stroke-dashoffset: 100; animation: draw 2.4s ease-in-out infinite alternate; }}
    @keyframes draw {{ 0%, 15% {{ stroke-dashoffset: 100; }} 70%, 100% {{ stroke-dashoffset: 0; }} }}
    {REDUCED_MOTION}
  </style>
  {"".join(out)}
</svg>"""


# ---------------------------------------------------------------------------
# 4. Tech stack orbit
# ---------------------------------------------------------------------------
def orbit():
    W, H, cx, cy = 900, 440, 450, 220
    rings = [
        (95, 22, [("React", "#61dafb"), ("JavaScript", "#f7df1e")]),
        (155, 34, [("HTML5", "#e34f26"), ("CSS3", "#1572b6"), ("PHP", "#8892bf")]),
        (205, 48, [("Python", "#3776ab"), ("MySQL", "#4479a1"), ("Git", "#f05032"), ("GitHub", "#e2e8f0"), ("Vercel", "#ffffff")]),
    ]
    import math
    out = []
    for r, dur, items in rings:
        ry = r * 0.72  # tilted ellipse for depth
        out.append(f'<ellipse cx="{cx}" cy="{cy}" rx="{r * 1.9}" ry="{ry}" fill="none" stroke="{BORDER}" stroke-dasharray="3 6"/>')
        n = len(items)
        for j, (label, color) in enumerate(items):
            w = len(label) * 8.6 + 40
            # motion along the ellipse via animateMotion
            begin = -dur * j / n
            path = f"M{cx + r * 1.9} {cy} A{r * 1.9} {ry} 0 1 1 {cx - r * 1.9} {cy} A{r * 1.9} {ry} 0 1 1 {cx + r * 1.9} {cy}"
            out.append(f"""
    <g>
      <animateMotion dur="{dur}s" begin="{begin:.2f}s" repeatCount="indefinite" path="{path}"/>
      <g transform="translate({-w / 2} -15)">
        <rect width="{w}" height="30" rx="15" fill="#0b1020" stroke="{color}" stroke-opacity="0.55"/>
        <circle cx="16" cy="15" r="5" fill="{color}"/>
        <text x="28" y="20" font-family="{SANS}" font-size="13" font-weight="600" fill="{TEXT}">{label}</text>
      </g>
    </g>""")
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Tech stack: React, JavaScript, HTML5, CSS3, PHP, Python, MySQL, Git, GitHub, Vercel">
  <title>Tech stack</title>
  <defs>
    {gradient("name")}
    <radialGradient id="core"><stop offset="0%" stop-color="{VIOLET}" stop-opacity="0.55"/><stop offset="100%" stop-color="{VIOLET}" stop-opacity="0"/></radialGradient>
  </defs>
  <style>{REDUCED_MOTION}</style>
  <rect width="{W}" height="{H}" rx="20" fill="{BG}" stroke="{BORDER}"/>
  <circle cx="{cx}" cy="{cy}" r="90" fill="url(#core)">
    <animate attributeName="r" values="80;100;80" dur="4s" repeatCount="indefinite"/>
  </circle>
  {"".join(out[:1])}{"".join(o for o in out[1:] if o.startswith("<ellipse"))}
  <circle cx="{cx}" cy="{cy}" r="42" fill="#0b1020" stroke="url(#name)" stroke-width="2"/>
  <text x="{cx}" y="{cy + 8}" text-anchor="middle" font-family="{MONO}" font-size="22" font-weight="700" fill="url(#name)">&lt;/&gt;</text>
  {"".join(o for o in out if not o.startswith("<ellipse"))}
  <text x="30" y="{H - 24}" font-family="{MONO}" font-size="12" fill="{MUTED}">// the tools I use every day</text>
</svg>"""


# ---------------------------------------------------------------------------
# 5. Process timeline
# ---------------------------------------------------------------------------
def process():
    W, H, total = 900, 210, 8
    steps = [("01", "Discovery", "We talk about your goals"),
             ("02", "Design", "Layout and content plan"),
             ("03", "Build", "Clean, fast, responsive code"),
             ("04", "Launch", "Live, tested, handed over")]
    xs = [112, 337, 562, 787]
    y = 70
    nodes = []
    for i, ((num, title, sub), x) in enumerate(zip(steps, xs)):
        at = 0.4 + i * 1.5
        nodes.append(f"""
  <circle cx="{x}" cy="{y}" r="26" fill="#0b1020" stroke="{BORDER}" stroke-width="2"/>
  <circle cx="{x}" cy="{y}" r="26" fill="none" stroke="url(#name)" stroke-width="2.5" opacity="0">
    <animate attributeName="opacity" dur="{total}s" repeatCount="indefinite" {timeline(at, at + .3, total, out=total - .4)}/>
  </circle>
  <circle cx="{x}" cy="{y}" r="26" fill="none" stroke="{VIOLET}" stroke-width="2" opacity="0">
    <animate attributeName="r" values="26;26;40;40" keyTimes="0;{at/total:.4f};{(at + .8)/total:.4f};1" dur="{total}s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="0;0;.8;0;0" keyTimes="0;{at/total:.4f};{(at + .05)/total:.4f};{(at + .8)/total:.4f};1" dur="{total}s" repeatCount="indefinite"/>
  </circle>
  <text x="{x}" y="{y + 6}" text-anchor="middle" font-family="{MONO}" font-size="16" font-weight="700" fill="{TEXT}">{num}</text>
  <text x="{x}" y="{y + 62}" text-anchor="middle" font-family="{SANS}" font-size="18" font-weight="700" fill="{TEXT}">{title}</text>
  <text x="{x}" y="{y + 86}" text-anchor="middle" font-family="{SANS}" font-size="13" fill="{MUTED}">{sub}</text>""")
    line_len = xs[-1] - xs[0]
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="How I work: Discovery, Design, Build, Launch">
  <title>How I work</title>
  <defs>{gradient("name", moving=False)}{line_gradient("pline", xs[0], xs[-1])}</defs>
  <style>{REDUCED_MOTION}</style>
  <rect width="{W}" height="{H}" rx="20" fill="{BG}" stroke="{BORDER}"/>
  <line x1="{xs[0]}" x2="{xs[-1]}" y1="{y}" y2="{y}" stroke="{BORDER}" stroke-width="3"/>
  <line x1="{xs[0]}" x2="{xs[-1]}" y1="{y}" y2="{y}" stroke="url(#pline)" stroke-width="3" stroke-dasharray="{line_len}" stroke-dashoffset="{line_len}">
    <animate attributeName="stroke-dashoffset" values="{line_len};{line_len};0;0;{line_len}" keyTimes="0;0.05;{(0.4 + 4.5)/total:.4f};{(total - .4)/total:.4f};1" dur="{total}s" repeatCount="indefinite"/>
  </line>
  {"".join(nodes)}
</svg>"""


# ---------------------------------------------------------------------------
# 6. Call-to-action button and footer
# ---------------------------------------------------------------------------
def cta():
    W, H = 420, 84
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Start a project: send me an email">
  <title>Start a project</title>
  <defs>
    {gradient("name")}
    <linearGradient id="shine" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="#fff" stop-opacity="0"/><stop offset="50%" stop-color="#fff" stop-opacity="0.55"/><stop offset="100%" stop-color="#fff" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="pill"><rect x="10" y="10" width="{W - 20}" height="{H - 20}" rx="{(H - 20) / 2}"/></clipPath>
    <filter id="glow" x="-20%" y="-60%" width="140%" height="220%"><feGaussianBlur stdDeviation="8"/></filter>
  </defs>
  <style>
    @keyframes nudge {{ 0%,100% {{ transform: translateX(0); }} 50% {{ transform: translateX(6px); }} }}
    .arrow {{ animation: nudge 1.2s ease-in-out infinite; }}
    {REDUCED_MOTION}
  </style>
  <rect x="14" y="16" width="{W - 28}" height="{H - 28}" rx="28" fill="url(#name)" filter="url(#glow)" opacity="0.6">
    <animate attributeName="opacity" values="0.35;0.75;0.35" dur="2.4s" repeatCount="indefinite"/>
  </rect>
  <g clip-path="url(#pill)">
    <rect x="10" y="10" width="{W - 20}" height="{H - 20}" fill="url(#name)"/>
    <rect x="-140" y="10" width="120" height="{H - 20}" fill="url(#shine)" transform="skewX(-20)">
      <animate attributeName="x" values="-160;{W + 60}" dur="2.8s" repeatCount="indefinite"/>
    </rect>
  </g>
  <text x="{W / 2 - 14}" y="{H / 2 + 7}" text-anchor="middle" font-family="{SANS}" font-size="20" font-weight="800" fill="#0b1020">Start a project</text>
  <g class="arrow"><path d="M{W / 2 + 76} {H / 2} h18 m-7 -7 l7 7 l-7 7" stroke="#0b1020" stroke-width="3" fill="none" stroke-linecap="round" stroke-linejoin="round"/></g>
</svg>"""


def footer():
    W, H = 900, 150
    waves = "".join(f"""
  <path fill="url(#name)" fill-opacity="{op}">
    <animate attributeName="d" dur="{d}s" repeatCount="indefinite"
      values="M0 {y} Q225 {y - a} 450 {y} T900 {y} V0 H0Z;M0 {y} Q225 {y + a} 450 {y} T900 {y} V0 H0Z;M0 {y} Q225 {y - a} 450 {y} T900 {y} V0 H0Z"/>
  </path>""" for y, a, d, op in ((30, 22, 9, .18), (22, 16, 7, .25), (14, 12, 5, .35)))
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Let's build something great together">
  <title>Thanks for visiting</title>
  <defs>{gradient("name")}</defs>
  <style>
    @keyframes breathe {{ 0%,100% {{ opacity: .75; }} 50% {{ opacity: 1; }} }}
    .t {{ animation: breathe 3s ease-in-out infinite; }}
    {REDUCED_MOTION}
  </style>
  {waves}
  <text x="{W / 2}" y="100" text-anchor="middle" class="t" font-family="{SANS}" font-size="30" font-weight="800" fill="url(#name)">Let's build something great together.</text>
  <text x="{W / 2}" y="130" text-anchor="middle" font-family="{MONO}" font-size="12" fill="{MUTED}">thanks for visiting . made with pure SVG, no external services</text>
</svg>"""


# ---------------------------------------------------------------------------
# 7. Boot sequence
# ---------------------------------------------------------------------------
def boot():
    W, H, total = 900, 360, 11
    steps = [
        ("Loading developer profile", "natan.souza"),
        ("Mounting front-end", "React . JavaScript . HTML . CSS"),
        ("Starting back-end services", "PHP . Python"),
        ("Connecting database", "MySQL"),
        ("Checking availability", "open to remote work"),
        ("Syncing time zone", "UTC-4 / US hours overlap"),
    ]
    out, t, y = [], 0.8, 92
    for label, detail in steps:
        out.append(f"""
    <g opacity="0"><animate attributeName="opacity" dur="{total}s" repeatCount="indefinite" {timeline(t, t + .1, total, out=total - .5)}/>
      <text x="30" y="{y}" fill="{MUTED}">[</text>
      <text x="40" y="{y}" fill="{AMBER}">
        <animate attributeName="fill" dur="{total}s" repeatCount="indefinite" values="{AMBER};{AMBER};{GREEN};{GREEN}" keyTimes="0;{(t + .9)/total:.4f};{(t + .91)/total:.4f};1" calcMode="discrete"/>
        <tspan>..</tspan></text>
      <text x="40" y="{y}" fill="{GREEN}" opacity="0"><animate attributeName="opacity" dur="{total}s" repeatCount="indefinite" values="0;0;1;1" keyTimes="0;{(t + .9)/total:.4f};{(t + .91)/total:.4f};1" calcMode="discrete"/>OK</text>
      <text x="64" y="{y}" fill="{MUTED}">]</text>
      <text x="86" y="{y}" fill="{TEXT}">{label}</text>
      <rect x="380" y="{y - 11}" width="200" height="12" rx="6" fill="#111827" stroke="{BORDER}"/>
      <rect x="380" y="{y - 11}" width="0" height="12" rx="6" fill="url(#bar)">
        <animate attributeName="width" dur="{total}s" repeatCount="indefinite" values="0;0;200;200;0" keyTimes="0;{t/total:.4f};{(t + .9)/total:.4f};{(total - .5)/total:.4f};1"/>
      </rect>
      <text x="600" y="{y}" fill="{VIOLET}">{detail}</text>
    </g>""")
        t += 1.1
        y += 34
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Boot sequence loading Natan's developer profile">
  <title>Booting</title>
  <defs>{line_gradient("bar", 380, 580)}</defs>
  <style>
    .scan {{ animation: scan 6s linear infinite; }}
    @keyframes scan {{ from {{ transform: translateY(-40px); }} to {{ transform: translateY({H}px); }} }}
    @keyframes blink {{ 50% {{ opacity: 0; }} }}
    .cursor {{ animation: blink 1s step-end infinite; }}
    {REDUCED_MOTION}
  </style>
  <rect width="{W}" height="{H}" rx="16" fill="#05070d" stroke="{BORDER}"/>
  <g font-family="{MONO}" font-size="14">
    <text x="30" y="46" fill="{CYAN}" font-weight="700">NATAN.OS</text>
    <text x="112" y="46" fill="{MUTED}">v2.0 . booting developer environment</text>
    {"".join(out)}
    <g opacity="0"><animate attributeName="opacity" dur="{total}s" repeatCount="indefinite" {timeline(t + .2, t + .3, total, out=total - .5)}/>
      <text x="30" y="{y + 10}" fill="{GREEN}" font-weight="700">READY.</text>
      <text x="96" y="{y + 10}" fill="{TEXT}">Let's build your website.</text>
      <rect x="300" y="{y - 4}" width="9" height="17" fill="{TEXT}" class="cursor"/>
    </g>
  </g>
  <rect class="scan" x="0" y="0" width="{W}" height="40" fill="{CYAN}" opacity="0.05"/>
</svg>"""


# ---------------------------------------------------------------------------
# 8. Rotating wireframe globe with routes from Brazil
# ---------------------------------------------------------------------------
def globe():
    W, H, cx, cy, R = 900, 440, 450, 225, 160
    meridians = "".join(f"""
    <ellipse cx="{cx}" cy="{cy}" ry="{R}" rx="{R}" fill="none">
      <animate attributeName="rx" values="{R};0;{R}" dur="8s" begin="-{i * 8 / 12:.2f}s" repeatCount="indefinite" calcMode="spline" keySplines=".45 0 .55 1;.45 0 .55 1" keyTimes="0;.5;1"/>
    </ellipse>""" for i in range(12))
    import math
    parallels = "".join(
        f'<ellipse cx="{cx}" cy="{cy + R * math.sin(a)}" rx="{R * math.cos(a):.1f}" ry="{R * math.cos(a) * 0.12:.1f}" fill="none"/>'
        for a in [math.radians(d) for d in (-60, -30, 0, 30, 60)])
    home = (cx - 10, cy + 80, "Brazil")
    places = [(cx - 70, cy - 70, "USA", 0), (cx - 40, cy - 115, "Canada", .6),
              (cx + 60, cy - 85, "Europe", 1.2), (cx + 120, cy + 40, "Australia", 1.8)]
    routes = []
    for (x, y, name, d) in places:
        mx, my = (home[0] + x) / 2, min(home[1], y) - 70
        path = f"M{home[0]} {home[1]} Q{mx} {my} {x} {y}"
        routes.append(f"""
    <path d="{path}" fill="none" stroke="url(#route)" stroke-width="2.5" stroke-dasharray="40 300" stroke-linecap="round">
      <animate attributeName="stroke-dashoffset" values="340;0" dur="2.4s" begin="{d}s" repeatCount="indefinite"/>
    </path>
    <path d="{path}" fill="none" stroke="{VIOLET}" stroke-opacity="0.25" stroke-width="1" stroke-dasharray="2 4"/>
    <circle cx="{x}" cy="{y}" r="4" fill="{PINK}"/>
    <circle cx="{x}" cy="{y}" r="4" fill="none" stroke="{PINK}" stroke-width="2">
      <animate attributeName="r" values="4;16" dur="2s" begin="{d}s" repeatCount="indefinite"/>
      <animate attributeName="opacity" values="1;0" dur="2s" begin="{d}s" repeatCount="indefinite"/>
    </circle>
    <text x="{x + 10}" y="{y - 8}" font-family="{MONO}" font-size="12" fill="{TEXT}">{name}</text>""")
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Rotating globe with routes from Brazil to the USA, Canada, Europe and Australia">
  <title>Working worldwide</title>
  <defs>
    {line_gradient("route", 300, 600)}
    <radialGradient id="sphere" cx="40%" cy="35%"><stop offset="0%" stop-color="#1e1b4b"/><stop offset="100%" stop-color="{BG}"/></radialGradient>
    <radialGradient id="halo"><stop offset="70%" stop-color="{CYAN}" stop-opacity="0"/><stop offset="85%" stop-color="{CYAN}" stop-opacity="0.25"/><stop offset="100%" stop-color="{CYAN}" stop-opacity="0"/></radialGradient>
  </defs>
  <style>{REDUCED_MOTION}</style>
  <rect width="{W}" height="{H}" rx="20" fill="{BG}" stroke="{BORDER}"/>
  <circle cx="{cx}" cy="{cy}" r="{R + 40}" fill="url(#halo)">
    <animate attributeName="r" values="{R + 34};{R + 46};{R + 34}" dur="5s" repeatCount="indefinite"/>
  </circle>
  <circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#sphere)" stroke="{CYAN}" stroke-opacity="0.5"/>
  <g stroke="{CYAN}" stroke-opacity="0.22">{meridians}{parallels}</g>
  {"".join(routes)}
  <circle cx="{home[0]}" cy="{home[1]}" r="6" fill="{GREEN}"/>
  <circle cx="{home[0]}" cy="{home[1]}" r="6" fill="none" stroke="{GREEN}" stroke-width="2">
    <animate attributeName="r" values="6;22" dur="1.6s" repeatCount="indefinite"/>
    <animate attributeName="opacity" values="1;0" dur="1.6s" repeatCount="indefinite"/>
  </circle>
  <text x="{home[0] - 14}" y="{home[1] + 22}" text-anchor="end" font-family="{MONO}" font-size="12" font-weight="700" fill="{GREEN}">Brazil (me)</text>
  <text x="30" y="44" font-family="{SANS}" font-size="20" font-weight="800" fill="{TEXT}">Remote. Worldwide.</text>
  <text x="30" y="68" font-family="{MONO}" font-size="12" fill="{MUTED}">// from Brazil to wherever your business is</text>
</svg>"""


# ---------------------------------------------------------------------------
# 9. Code rain divider
# ---------------------------------------------------------------------------
def rain():
    import random
    rnd = random.Random(7)
    W, H = 900, 120
    chars = "01{}<>/=;$#()[]"
    cols = []
    for x in range(8, W, 18):
        column = "".join(f'<tspan x="{x}" dy="16">{rnd.choice(chars).replace("<", "&lt;").replace(">", "&gt;")}</tspan>' for _ in range(16))
        d = 2.5 + rnd.random() * 4
        color = rnd.choice([CYAN, VIOLET, PINK, GREEN])
        cols.append(f'<text y="-{rnd.randint(0, 200)}" fill="{color}" class="drop" style="animation-duration:{d:.1f}s;animation-delay:-{rnd.random() * d:.1f}s">{column}</text>')
    return f"""
<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" role="img" aria-label="Falling code characters">
  <defs>
    <linearGradient id="fadeR" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stop-color="#fff" stop-opacity="0"/><stop offset="40%" stop-color="#fff" stop-opacity="1"/><stop offset="100%" stop-color="#fff" stop-opacity="0"/></linearGradient>
    <mask id="m"><rect width="{W}" height="{H}" fill="url(#fadeR)"/></mask>
  </defs>
  <style>
    .drop {{ animation: fall linear infinite; }}
    @keyframes fall {{ from {{ transform: translateY(-260px); }} to {{ transform: translateY({H + 60}px); }} }}
    {REDUCED_MOTION}
  </style>
  <rect width="{W}" height="{H}" rx="14" fill="#05070d"/>
  <g mask="url(#m)" font-family="{MONO}" font-size="14" opacity="0.8">{"".join(cols)}</g>
  <text x="{W / 2}" y="{H / 2 + 8}" text-anchor="middle" font-family="{MONO}" font-size="20" font-weight="700" fill="{TEXT}" style="paint-order:stroke" stroke="#05070d" stroke-width="6">while (true) {{ build(); ship(); }}</text>
</svg>"""


if __name__ == "__main__":
    for name, fn in [("hero.svg", hero), ("editor.svg", editor), ("services.svg", services),
                     ("orbit.svg", orbit), ("process.svg", process), ("cta.svg", cta), ("footer.svg", footer),
                     ("boot.svg", boot), ("globe.svg", globe), ("rain.svg", rain)]:
        write(name, fn())
