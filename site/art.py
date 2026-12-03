"""Hand-written SVG art for the site: engraved temple hero, card back, hatch texture.

Everything is drawn in code so it stays original and tiny.
"""
import math


def _hatch_rect(x, y, w, h, step, color, width=1.2, opacity=1.0):
    lines = []
    i = x + step / 2
    while i < x + w:
        lines.append(f'<line x1="{i:.1f}" y1="{y}" x2="{i:.1f}" y2="{y + h}"/>')
        i += step
    return (f'<g stroke="{color}" stroke-width="{width}" opacity="{opacity}">'
            + "".join(lines) + "</g>")


def _column(x, y, w, h, ink, bone):
    """A fluted column drawn with engraving strokes."""
    parts = [
        f'<rect x="{x - 8}" y="{y - 22}" width="{w + 16}" height="22" fill="{bone}" stroke="{ink}" stroke-width="2"/>',
        f'<rect x="{x - 14}" y="{y - 34}" width="{w + 28}" height="12" fill="{bone}" stroke="{ink}" stroke-width="2"/>',
        f'<rect x="{x}" y="{y}" width="{w}" height="{h}" fill="{bone}" stroke="{ink}" stroke-width="2"/>',
        # flutes, denser on the shaded right side
    ]
    flutes = []
    n = 9
    for k in range(1, n):
        fx = x + w * k / n
        sw = 0.8 + 1.6 * (k / n) ** 2
        flutes.append(f'<line x1="{fx:.1f}" y1="{y + 4}" x2="{fx:.1f}" y2="{y + h - 4}" stroke="{ink}" stroke-width="{sw:.2f}"/>')
    parts.append("".join(flutes))
    # shadow hatch on the right third
    parts.append(_hatch_rect(x + w * 0.7, y, w * 0.3, h, 3.2, ink, 0.9, 0.8))
    parts.append(f'<rect x="{x - 10}" y="{y + h}" width="{w + 20}" height="16" fill="{bone}" stroke="{ink}" stroke-width="2"/>')
    parts.append(f'<rect x="{x - 18}" y="{y + h + 16}" width="{w + 36}" height="12" fill="{bone}" stroke="{ink}" stroke-width="2"/>')
    return "".join(parts)


def hero_svg(ink="#120e0e", bone="#efe6d2", red="#c4161c"):
    W, H = 1600, 1000
    cx = W / 2
    # sun rays
    rays = []
    for i in range(72):
        a = i / 72 * math.tau
        r1, r2 = 250, 900 if i % 2 == 0 else 640
        rays.append(
            f'<line x1="{cx + r1 * math.cos(a):.1f}" y1="{520 + r1 * math.sin(a):.1f}" '
            f'x2="{cx + r2 * math.cos(a):.1f}" y2="{520 + r2 * math.sin(a):.1f}"/>')
    # concentric engraving rings inside the sun
    rings = "".join(
        f'<circle cx="{cx}" cy="520" r="{r}" fill="none" stroke="{red}" stroke-width="{1 + (240 - r) / 80:.2f}"/>'
        for r in range(40, 240, 14))
    cols_l = "".join(_column(x, 330, 70, 520, ink, bone) for x in (90, 260, 430))
    cols_r = "".join(_column(x, 330, 70, 520, ink, bone) for x in (1060, 1230, 1400))
    floor = []
    for i in range(14):
        y = 878 + i * i * 1.1 + i * 6
        floor.append(f'<line x1="0" y1="{y:.1f}" x2="{W}" y2="{y:.1f}"/>')
    for i in range(-12, 13):
        floor.append(f'<line x1="{cx + i * 30}" y1="878" x2="{cx + i * 240}" y2="{H}"/>')
    return f'''<svg class="hero-art" viewBox="0 0 {W} {H}" preserveAspectRatio="xMidYMid slice" aria-hidden="true">
  <rect width="{W}" height="{H}" fill="{red}"/>
  <g id="rays" stroke="{ink}" stroke-width="2" opacity=".35">{"".join(rays)}</g>
  <g id="sun">
    <circle cx="{cx}" cy="520" r="250" fill="{ink}"/>
    {rings}
  </g>
  <g id="figure" fill="{bone}">
    <path d="M{cx - 70} 880 C{cx - 80} 760 {cx - 60} 640 {cx - 40} 600 C{cx - 60} 560 {cx - 50} 500 {cx} 488 C{cx + 50} 500 {cx + 60} 560 {cx + 40} 600 C{cx + 60} 640 {cx + 80} 760 {cx + 70} 880 Z" fill="{ink}"/>
    <path d="M{cx - 24} 540 Q{cx} 520 {cx + 24} 540 L{cx + 18} 590 Q{cx} 600 {cx - 18} 590 Z" fill="{red}" opacity=".85"/>
  </g>
  <g id="floor" stroke="{ink}" stroke-width="1.5" opacity=".6">{"".join(floor)}</g>
  <g id="colsL">{cols_l}</g>
  <g id="colsR">{cols_r}</g>
  <g id="arch">
    <path d="M40 330 L40 250 Q{cx} -40 {W - 40} 250 L{W - 40} 330 Z" fill="{bone}" stroke="{ink}" stroke-width="3"/>
    <path d="M90 300 Q{cx} 10 {W - 90} 300" fill="none" stroke="{ink}" stroke-width="2"/>
    <path d="M140 300 Q{cx} 50 {W - 140} 300" fill="none" stroke="{ink}" stroke-width="1.2"/>
    {_hatch_rect(40, 300, W - 80, 30, 4, ink, 1, .9)}
    <g id="eye" transform="translate({cx} 150)">
      <path d="M-90 0 Q0 -62 90 0 Q0 62 -90 0 Z" fill="{bone}" stroke="{ink}" stroke-width="3"/>
      <g id="pupil"><circle r="30" fill="{ink}"/><circle r="12" fill="{red}"/><circle cx="-9" cy="-9" r="5" fill="{bone}"/></g>
      <path d="M-90 0 Q0 -62 90 0" fill="none" stroke="{ink}" stroke-width="6"/>
    </g>
  </g>
</svg>'''


def card_back_symbol(ink="#120e0e", bone="#efe6d2", red="#c4161c"):
    W, H = 200, 345
    cx, cy = W / 2, H / 2
    rays = "".join(
        f'<line x1="{cx + 26 * math.cos(i / 32 * math.tau):.1f}" y1="{cy + 26 * math.sin(i / 32 * math.tau):.1f}" '
        f'x2="{cx + (70 if i % 2 else 52) * math.cos(i / 32 * math.tau):.1f}" y2="{cy + (70 if i % 2 else 52) * math.sin(i / 32 * math.tau):.1f}"/>'
        for i in range(32))
    stars = "".join(
        f'<circle cx="{x}" cy="{y}" r="1.4"/>'
        for x, y in [(36, 60), (164, 60), (36, 285), (164, 285), (60, 120), (140, 225), (140, 120), (60, 225)])
    hatch = "".join(f'<line x1="{x}" y1="14" x2="{x}" y2="{H - 14}"/>' for x in range(18, W - 14, 5))
    return f'''<symbol id="card-back" viewBox="0 0 {W} {H}">
  <rect width="{W}" height="{H}" fill="{ink}"/>
  <g stroke="{bone}" stroke-width=".5" opacity=".12">{hatch}</g>
  <rect x="8" y="8" width="{W - 16}" height="{H - 16}" rx="6" fill="none" stroke="{bone}" stroke-width="1.5"/>
  <rect x="14" y="14" width="{W - 28}" height="{H - 28}" rx="4" fill="none" stroke="{red}" stroke-width="1"/>
  <g stroke="{bone}" stroke-width="1.2">{rays}</g>
  <circle cx="{cx}" cy="{cy}" r="22" fill="{red}" stroke="{bone}" stroke-width="1.5"/>
  <path d="M{cx - 14} {cy} Q{cx} {cy - 10} {cx + 14} {cy} Q{cx} {cy + 10} {cx - 14} {cy} Z" fill="{bone}"/>
  <circle cx="{cx}" cy="{cy}" r="4" fill="{ink}"/>
  <path d="M{cx} 30 L{cx + 5} 44 L{cx} 58 L{cx - 5} 44 Z M{cx} {H - 30} L{cx + 5} {H - 44} L{cx} {H - 58} L{cx - 5} {H - 44} Z" fill="{bone}"/>
  <g fill="{bone}">{stars}</g>
</symbol>'''


def hatch_bg(ink="#120e0e"):
    lines = "".join(f'<line x1="{i}" y1="0" x2="{i - 400}" y2="400"/>' for i in range(0, 800, 7))
    return (f'<svg class="hatch" viewBox="0 0 400 400" preserveAspectRatio="xMidYMid slice" aria-hidden="true">'
            f'<g stroke="{ink}" stroke-width=".5" opacity=".25">{lines}</g></svg>')


def sprite():
    """Hidden SVG with the card back symbol and the duotone filter."""
    return f'''<svg width="0" height="0" style="position:absolute" aria-hidden="true">
  <defs>
    <filter id="duotone" color-interpolation-filters="sRGB">
      <feColorMatrix type="matrix" values=".33 .33 .33 0 0  .33 .33 .33 0 0  .33 .33 .33 0 0  0 0 0 1 0"/>
      <feComponentTransfer>
        <feFuncR type="table" tableValues="0.07 0.94"/>
        <feFuncG type="table" tableValues="0.055 0.90"/>
        <feFuncB type="table" tableValues="0.055 0.82"/>
      </feComponentTransfer>
    </filter>
  </defs>
  {card_back_symbol()}
</svg>'''
