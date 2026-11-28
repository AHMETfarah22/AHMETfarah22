"""Generate assets/banner-journey.svg.

Usage: python scripts/make_banner.py assets/banner-journey.svg
Edit SIGNS to change the countries and cities on the road.
"""
import sys

OUT = sys.argv[1]

# Road bend offsets over time (0 = straight, - = bends left, + = bends right)
D = [0, 0, -110, -110, 0, 0, 110, 110, 0]
KT = "0;.12;.24;.36;.48;.6;.72;.84;1"
SPL = ";".join([".45 0 .55 1"] * (len(D) - 1))
DUR = "24s"


def fx(x, d, k):
    return round(x + k * d, 1)


def shapes(fn):
    return ";".join(fn(d) for d in D)


def anim_d(fn):
    return (f'<animate attributeName="d" dur="{DUR}" repeatCount="indefinite" '
            f'calcMode="spline" keyTimes="{KT}" keySplines="{SPL}" values="{shapes(fn)}"/>')


shoulder = lambda d: (f"M660 340 C790 258 {fx(955,d,.6)} 168 {fx(982,d,1)} 118 "
                      f"L{fx(1018,d,1)} 118 C{fx(1036,d,.6)} 170 1140 252 1270 340 Z")
asphalt = lambda d: (f"M700 340 C820 260 {fx(960,d,.6)} 170 {fx(985,d,1)} 118 "
                     f"L{fx(1015,d,1)} 118 C{fx(1030,d,.6)} 170 1120 250 1230 340 Z")
edge_l = lambda d: f"M712 340 C830 260 {fx(962,d,.6)} 170 {fx(986,d,1)} 118"
edge_r = lambda d: f"M1218 340 C1112 250 {fx(1029,d,.6)} 170 {fx(1014,d,1)} 118"
refl_l = lambda d: f"M690 340 C812 258 {fx(958,d,.6)} 168 {fx(983,d,1)} 118"
refl_r = lambda d: f"M1240 340 C1128 250 {fx(1032,d,.6)} 170 {fx(1017,d,1)} 118"
centre = lambda d: f"M965 340 C988 262 {fx(998,d,.6)} 182 {fx(1000,d,1)} 118"


def road_path(fn, attrs):
    return f'<path d="{fn(0)}" {attrs}>{anim_d(fn)}</path>'


# Signs that pass by: (text, kind)
SIGNS = [
    ("Somalia", "country"),
    ("Bosaso", "city"),
    ("Garowe", "city"),
    ("Mogadishu", "city"),
    ("Kenya", "country"),
    ("Ethiopia", "country"),
    ("UAE", "country"),
    ("Türkiye", "country"),
    ("Çanakkale", "city"),
    ("Ankara", "city"),
    ("United Kingdom", "country"),
    ("Canada", "country"),
]
GAP = 2.0                    # seconds between signs
CYCLE = GAP * len(SIGNS)      # full loop
MOVE = 4.2                    # seconds a sign takes from horizon to past the car
MOVE_PCT = round(MOVE / CYCLE * 100, 2)


def sign_svg(i, text, kind):
    fill = "#1D4ED8" if kind == "country" else "#0F6B3E"
    w = max(96, int(len(text) * 12.5 + 34))
    label = "Welcome to" if kind == "country" else ""
    board_y = -112
    h = 48 if label else 40
    txt_y = board_y + (36 if label else 27)
    parts = [
        f'<g class="sign" style="animation-delay:-{round(i*GAP,2)}s, 0s">',
        f'<g class="grow" style="animation-delay:-{round(i*GAP,2)}s">',
        '<rect x="-2.5" y="-72" width="5" height="72" fill="#8A9BB0"/>',
        f'<rect x="{-w//2}" y="{board_y}" width="{w}" height="{h}" rx="5" fill="{fill}" stroke="#FFFFFF" stroke-width="2"/>',
    ]
    if label:
        parts.append(f'<text x="0" y="{board_y+15}" text-anchor="middle" class="s-small">{label}</text>')
    parts.append(f'<text x="0" y="{txt_y}" text-anchor="middle" class="s-big">{text}</text>')
    parts.append('</g></g>')
    return "".join(parts)


def sign_route(d):
    return f"path('M{fx(1024,d,1)} 124 C{fx(1062,d,.6)} 182 1150 262 1300 384')"

# keyframe percentages that match the road's keyTimes
_kt = [float(k) * 100 for k in KT.split(";")]
bend_frames = "\n        ".join(
    f"{round(p,2)}% {{ offset-path: {sign_route(d)}; animation-timing-function: cubic-bezier(.45,0,.55,1); }}"
    for p, d in zip(_kt, D)
)

signs_markup ="\n    ".join(sign_svg(i, t, k) for i, (t, k) in enumerate(SIGNS))


# --- street lamps on the left side -------------------------------------------
N_LAMPS = 6
LAMP_GAP = 1.0
LAMP_CYCLE = N_LAMPS * LAMP_GAP
LAMP_MOVE = 3.0
LAMP_PCT = round(LAMP_MOVE / LAMP_CYCLE * 100, 2)


def lamp_route(d):
    return f"path('M{fx(976,d,1)} 124 C{fx(938,d,.6)} 182 850 262 690 384')"


lamp_bend = "\n        ".join(
    f"{round(p,2)}% {{ offset-path: {lamp_route(d)}; animation-timing-function: cubic-bezier(.45,0,.55,1); }}"
    for p, d in zip(_kt, D)
)


def lamp_svg(i):
    dl = round(i * LAMP_GAP, 2)
    return (f'<g class="lamp" style="animation-delay:-{dl}s, 0s"><g class="lgrow" style="animation-delay:-{dl}s">'
            '<circle cx="24" cy="-112" r="22" fill="url(#lampGlow)"/>'
            '<rect x="-2" y="-120" width="4" height="120" fill="#5E6B7D"/>'
            '<path d="M0 -119 Q10 -124 20 -121" fill="none" stroke="#5E6B7D" stroke-width="3"/>'
            '<rect x="17" y="-123" width="14" height="5" rx="2" fill="#E8EDF3"/>'
            '</g></g>')


lamps_markup = "\n    ".join(lamp_svg(i) for i in range(N_LAMPS))

# --- stars ---------------------------------------------------------------------
import random
random.seed(7)
_stars = []
for k in range(55):
    x = random.uniform(10, 1190); y = random.uniform(8, 108)
    r = random.choice([.6, .7, .8, 1.0, 1.2])
    o = round(random.uniform(.25, .8), 2)
    cls = ' class="tw"' if k % 6 == 0 else ''
    style = f' style="animation-delay:-{round(random.uniform(0,4),1)}s"' if cls else ''
    _stars.append(f'<circle cx="{x:.0f}" cy="{y:.0f}" r="{r}" fill="#DCE6FF" opacity="{o}"{cls}{style}/>')
stars_markup = "".join(_stars)

glow_cx = ";".join(str(fx(1000, d, 1)) for d in D)

svg = f'''<svg xmlns="http://www.w3.org/2000/svg" width="1200" height="340" viewBox="0 0 1200 340" role="img" aria-labelledby="t d">
  <title id="t">Ahmed Farah Mohamed, full-stack developer</title>
  <desc id="d">Ahmed drives a car with its headlights on along an endless winding highway under the stars, past street lamps. Signs for Somalia, Bosaso, Garowe, Mogadishu, Kenya, Ethiopia, the UAE, Türkiye, Çanakkale, Ankara, the United Kingdom and Canada pass by as the road runs on toward a glowing horizon.</desc>
  <defs>
    <clipPath id="card"><rect width="1200" height="340" rx="18"/></clipPath>
    <linearGradient id="sky" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#0A1422"/><stop offset="1" stop-color="#13243B"/>
    </linearGradient>
    <linearGradient id="ground" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0" stop-color="#0F1D30"/><stop offset="1" stop-color="#0A1422"/>
    </linearGradient>
    <radialGradient id="dawn" cx="1000" cy="118" r="260" gradientUnits="userSpaceOnUse">
      <animate attributeName="cx" dur="{DUR}" repeatCount="indefinite" calcMode="spline" keyTimes="{KT}" keySplines="{SPL}" values="{glow_cx}"/>
      <stop offset="0" stop-color="#FFB224" stop-opacity=".55"/>
      <stop offset=".35" stop-color="#FF8A3D" stop-opacity=".18"/>
      <stop offset="1" stop-color="#FF8A3D" stop-opacity="0"/>
    </radialGradient>
    <radialGradient id="lampGlow">
      <stop offset="0" stop-color="#FFD27A" stop-opacity=".7"/>
      <stop offset="1" stop-color="#FFB224" stop-opacity="0"/>
    </radialGradient>
    <linearGradient id="beamG" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0" stop-color="#FFE7A8" stop-opacity=".28"/>
      <stop offset="1" stop-color="#FFE7A8" stop-opacity="0"/>
    </linearGradient>
    <linearGradient id="asphaltG" x1="0" y1="1" x2="0" y2="0">
      <stop offset="0" stop-color="#323C4A"/><stop offset="1" stop-color="#1F2937"/>
    </linearGradient>
    <pattern id="grain" width="6" height="6" patternUnits="userSpaceOnUse">
      <circle cx="1" cy="2" r=".6" fill="#FFFFFF" opacity=".05"/>
      <circle cx="4" cy="5" r=".5" fill="#000000" opacity=".18"/>
    </pattern>
    <linearGradient id="fadeG" x1="0" y1="118" x2="0" y2="200" gradientUnits="userSpaceOnUse">
      <stop offset="0" stop-color="#fff" stop-opacity="0"/><stop offset="1" stop-color="#fff" stop-opacity="1"/>
    </linearGradient>
    <mask id="fade" maskUnits="userSpaceOnUse" x="0" y="0" width="1200" height="340">
      <rect width="1200" height="340" fill="url(#fadeG)"/>
    </mask>
    <style>
      .name {{ font: 700 52px 'Segoe UI', 'Helvetica Neue', Arial, sans-serif; letter-spacing: -1.2px; fill: #F2F5F8; }}
      .line {{ font: 400 22px 'Segoe UI', 'Helvetica Neue', Arial, sans-serif; fill: #B9C6D6; }}
      .tag  {{ font: 600 16px 'Segoe UI', 'Helvetica Neue', Arial, sans-serif; fill: #FFB224; }}
      .s-big   {{ font: 700 20px 'Segoe UI', 'Segoe UI Emoji', 'Helvetica Neue', Arial, sans-serif; fill: #FFFFFF; }}
      .s-small {{ font: 600 11px 'Segoe UI', 'Helvetica Neue', Arial, sans-serif; fill: #DCE6FF; }}
      .plate   {{ font: 800 11px 'Segoe UI', 'Helvetica Neue', Arial, sans-serif; fill: #0E1A2B; letter-spacing: 1px; }}
      .centre {{ stroke-dasharray: 20 18; animation: flow .7s linear infinite; }}
      .edge-flow {{ stroke-dasharray: 3 26; animation: flow2 .9s linear infinite; }}
      .sign {{
        offset-path: {sign_route(0)};
        offset-rotate: 0deg;
        animation: pass {CYCLE}s linear infinite, bend {DUR} linear infinite;
      }}
      @keyframes bend {{
        {bend_frames}
      }}
      .grow {{ animation: grow {CYCLE}s linear infinite; }}
      @keyframes pass {{
        0%   {{ offset-distance: 0%; opacity: 0; animation-timing-function: cubic-bezier(.75,0,1,1); }}
        3%   {{ opacity: 1; }}
        {MOVE_PCT}% {{ offset-distance: 100%; opacity: 1; }}
        {MOVE_PCT + 0.1}%, 100% {{ offset-distance: 100%; opacity: 0; }}
      }}
      @keyframes grow {{
        0%   {{ transform: scale(.05); animation-timing-function: cubic-bezier(.75,0,1,1); }}
        {MOVE_PCT}% {{ transform: scale(1.7); }}
        {MOVE_PCT + 0.1}%, 100% {{ transform: scale(1.7); }}
      }}
      .lamp {{
        offset-path: {lamp_route(0)};
        offset-rotate: 0deg;
        animation: lpass {LAMP_CYCLE}s linear infinite, lbend {DUR} linear infinite;
      }}
      .lgrow {{ animation: lgrow {LAMP_CYCLE}s linear infinite; }}
      @keyframes lbend {{
        {lamp_bend}
      }}
      @keyframes lpass {{
        0%   {{ offset-distance: 0%; opacity: 0; animation-timing-function: cubic-bezier(.75,0,1,1); }}
        5%   {{ opacity: 1; }}
        {LAMP_PCT}% {{ offset-distance: 100%; opacity: 1; }}
        {LAMP_PCT + 0.1}%, 100% {{ offset-distance: 100%; opacity: 0; }}
      }}
      @keyframes lgrow {{
        0%   {{ transform: scale(.05); animation-timing-function: cubic-bezier(.75,0,1,1); }}
        {LAMP_PCT}% {{ transform: scale(1.6); }}
        {LAMP_PCT + 0.1}%, 100% {{ transform: scale(1.6); }}
      }}
      .tw {{ animation: twinkle 3.5s ease-in-out infinite; }}
      @keyframes twinkle {{ 0%, 100% {{ opacity: .9; }} 50% {{ opacity: .15; }} }}
      .car {{ animation: sway {DUR} ease-in-out infinite; }}
      @keyframes sway {{
        0%, 12% {{ transform: translateX(0) rotate(0deg); }}
        24%, 36% {{ transform: translateX(-14px) rotate(-1.5deg); }}
        48%, 60% {{ transform: translateX(0) rotate(0deg); }}
        72%, 84% {{ transform: translateX(14px) rotate(1.5deg); }}
        100% {{ transform: translateX(0) rotate(0deg); }}
      }}
      .tail {{ animation: blink 1.4s ease-in-out infinite; }}
      @keyframes flow  {{ from {{ stroke-dashoffset: 0; }} to {{ stroke-dashoffset: 38; }} }}
      @keyframes flow2 {{ from {{ stroke-dashoffset: 0; }} to {{ stroke-dashoffset: 29; }} }}
      @keyframes blink {{ 0%, 100% {{ opacity: 1; }} 50% {{ opacity: .55; }} }}
      @media (prefers-reduced-motion: reduce) {{
        .centre, .edge-flow, .tail, .car {{ animation: none; }}
        .sign, .grow, .lamp, .lgrow {{ animation: none; opacity: 0; }}
        .tw {{ animation: none; }}
      }}
    </style>
  </defs>

  <g clip-path="url(#card)">
    <rect width="1200" height="340" fill="url(#sky)"/>
    <rect y="118" width="1200" height="222" fill="url(#ground)"/>
    <rect width="1200" height="340" fill="url(#dawn)"/>
    {stars_markup}
    <path d="M520 118 C580 116 620 108 680 104 C730 100 760 109 810 104 C860 99 900 92 950 101 C990 108 1030 106 1070 98 C1110 90 1150 99 1200 96 L1200 118 Z" fill="#0B1626" opacity=".9"/>
    <line x1="560" y1="118" x2="1200" y2="118" stroke="#FFB224" stroke-opacity=".35" stroke-width="1"/>

    <g mask="url(#fade)">
      {road_path(shoulder, 'fill="#1A2A3F"')}
      {road_path(asphalt, 'fill="url(#asphaltG)"')}
      {road_path(asphalt, 'fill="url(#grain)"')}
      {road_path(edge_l, 'fill="none" stroke="#E8EDF3" stroke-width="3"')}
      {road_path(edge_r, 'fill="none" stroke="#E8EDF3" stroke-width="3"')}
      {road_path(refl_l, 'fill="none" stroke="#FFB224" stroke-width="2.5" stroke-linecap="round" class="edge-flow" opacity=".8"')}
      {road_path(refl_r, 'fill="none" stroke="#FF5A4E" stroke-width="2.5" stroke-linecap="round" class="edge-flow" opacity=".8"')}
      {road_path(centre, 'fill="none" stroke="#FFC94D" stroke-width="4" class="centre"')}
    </g>
    <ellipse cx="1000" cy="119" rx="40" ry="5" fill="#FFD27A" opacity=".55">
      <animate attributeName="cx" dur="{DUR}" repeatCount="indefinite" calcMode="spline" keyTimes="{KT}" keySplines="{SPL}" values="{glow_cx}"/>
    </ellipse>

    <!-- street lamps passing by -->
    {lamps_markup}

    <!-- signs passing by -->
    {signs_markup}

    <!-- Ahmed's car, seen from behind -->
    <g transform="translate(1096 300)">
      <g class="car">
        <polygon points="-50,-18 50,-18 24,-96 -30,-96" fill="url(#beamG)"/>
        <ellipse cx="0" cy="24" rx="58" ry="8" fill="#000" opacity=".4"/>
        <rect x="-50" y="6" width="16" height="22" rx="4" fill="#060C16"/>
        <rect x="34" y="6" width="16" height="22" rx="4" fill="#060C16"/>
        <path d="M-34 -22 Q-30 -40 -14 -42 L14 -42 Q30 -40 34 -22 Z" fill="#2F6FD0"/>
        <path d="M-27 -24 Q-24 -36 -12 -37 L12 -37 Q24 -36 27 -24 Z" fill="#0B1626"/>
        <circle cx="-8" cy="-29" r="6" fill="#3B4A5E"/>
        <path d="M-17 -24 Q-8 -34 1 -24 Z" fill="#3B4A5E"/>
        <rect x="-48" y="-24" width="96" height="40" rx="10" fill="#3D8BFF"/>
        <rect x="-48" y="-6" width="96" height="3" fill="#2F6FD0"/>
        <rect class="tail" x="-44" y="-17" width="20" height="8" rx="3" fill="#FF5A4E"/>
        <rect class="tail" x="24" y="-17" width="20" height="8" rx="3" fill="#FF5A4E"/>
        <rect x="-22" y="0" width="44" height="13" rx="2" fill="#F2F5F8" stroke="#0E1A2B" stroke-width="1"/>
        <text x="0" y="10.5" text-anchor="middle" class="plate">AHMED</text>
      </g>
    </g>

    <text x="64" y="132" class="name">Ahmed Farah Mohamed</text>
    <text x="64" y="180" class="line">From Somalia to Ankara, building learning</text>
    <text x="64" y="210" class="line">platforms for students. The road keeps going.</text>
    <text x="64" y="266" class="tag">Full-stack developer, Ankara</text>
  </g>
</svg>
'''

with open(OUT, "w", encoding="utf-8", newline="\n") as f:
    f.write(svg)
print("wrote", OUT, len(svg), "bytes; sign move", MOVE_PCT, "%")
