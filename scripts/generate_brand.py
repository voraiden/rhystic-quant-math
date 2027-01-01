"""Regenerate every Rhystic Math graphic. Visual rules: BRAND_GUIDELINES.md.

Usage: python scripts/generate_brand.py FONT_DIR

FONT_DIR holds the variable fonts Inter.ttf and JBMono.ttf (SIL OFL, from
github.com/google/fonts). Text is outlined so SVGs render without those fonts.
The official emblem is embedded from assets/brand/rhystic-emblem.png; it is only
ever scaled, never redrawn or recoloured. Requires fonttools and pillow.
"""

import base64
import io
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib import instancer
from PIL import Image

MIDNIGHT, GRAPHITE, DEEP, ORBITAL, SILVER, PLATINUM = "#080B12", "#181B20", "#15294A", "#638DDF", "#C4CCD8", "#F1F4F9"
ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "assets" / "brand"
TAGLINE = "Mathematics. Markets. Intelligence."


class Face:
    def __init__(self, path, **axes):
        font = instancer.instantiateVariableFont(TTFont(path), axes)
        self.glyphs, self.cmap = font.getGlyphSet(), font.getBestCmap()
        self.upm = font["head"].unitsPerEm

    def width(self, s, size, tracking=0.0):
        return sum(self.glyphs[self.cmap[ord(c)]].width for c in s) * size / self.upm + tracking * size * (len(s) - 1)

    def text(self, s, x, y, size, fill, tracking=0.0, anchor="start"):
        if anchor != "start":
            x -= self.width(s, size, tracking) * (0.5 if anchor == "middle" else 1)
        scale, parts = size / self.upm, []
        for ch in s:
            glyph = self.glyphs[self.cmap[ord(ch)]]
            pen = SVGPathPen(self.glyphs)
            glyph.draw(pen)
            if pen.getCommands():
                parts.append(f'<path transform="translate({x:.2f} {y}) scale({scale:.5f} {-scale:.5f})" d="{pen.getCommands()}"/>')
            x += glyph.width * scale + tracking * size
        return f'<g fill="{fill}">{"".join(parts)}</g>'


_cache = {}


def emblem(cx, cy, size, opacity=1.0):
    """Place the official emblem, scaled only, centred on (cx, cy)."""
    pixels = min(1254, max(256, int(size * 2)))
    if pixels not in _cache:
        image = Image.open(OUT / "rhystic-emblem.png").convert("RGBA")
        if pixels != image.width:
            image = image.resize((pixels, pixels), Image.LANCZOS)
        buffer = io.BytesIO()
        image.save(buffer, "PNG", optimize=True)
        _cache[pixels] = base64.b64encode(buffer.getvalue()).decode()
    return (f'<image x="{cx - size / 2:.1f}" y="{cy - size / 2:.1f}" width="{size}" height="{size}" opacity="{opacity}" '
            f'href="data:image/png;base64,{_cache[pixels]}"/>')


def rect(x, y, w, h, fill, stroke="none", r=0):
    return f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" stroke="{stroke}"/>'


def line(x1, y1, x2, y2, color=DEEP, width=1.5):
    return f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{color}" stroke-width="{width}"/>'


def arrow(x1, y1, x2, y2):
    dx, dy = x2 - x1, y2 - y1
    n = (dx * dx + dy * dy) ** 0.5
    ux, uy = dx / n, dy / n
    head = f"{x2},{y2} {x2 - 10 * ux - 5 * uy:.1f},{y2 - 10 * uy + 5 * ux:.1f} {x2 - 10 * ux + 5 * uy:.1f},{y2 - 10 * uy - 5 * ux:.1f}"
    return line(x1, y1, x2, y2, ORBITAL) + f'<polygon points="{head}" fill="{ORBITAL}"/>'


def orbits(cx, cy, r, opacity=0.55):
    """Background orbital geometry: thin ellipses in Deep Blue."""
    rings = "".join(f'<ellipse cx="{cx}" cy="{cy}" rx="{r * k:.0f}" ry="{r * k * 0.36:.0f}" transform="rotate(-18 {cx} {cy})"/>'
                    for k in (1.0, 1.45, 2.0, 2.7))
    return f'<g fill="none" stroke="{DEEP}" stroke-width="1.5" opacity="{opacity + 0.3}">{rings}</g>'


def svg(name, w, h, body, title):
    path = OUT / name
    path.write_text(
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" role="img">'
        f"<title>{title}</title>{rect(0, 0, w, h, MIDNIGHT)}{body}</svg>\n",
        encoding="utf-8", newline="\n")


DIVISIONS = [
    ("foundations", "I", "Foundations", "probability · expectation · sampling error"),
    ("mathematical-methods", "II", "Mathematical Methods", "linear algebra · calculus · optimisation"),
    ("financial-econometrics", "III", "Financial Econometrics", "regression · cointegration · GARCH"),
    ("stochastic-systems", "IV", "Stochastic Systems", "random walks · Brownian motion · Itô"),
    ("asset-pricing", "V", "Asset Pricing", "options · Greeks · factor models"),
    ("portfolio-science", "VI", "Portfolio Science", "allocation · shrinkage · Kelly"),
    ("risk-analytics", "VII", "Risk Analytics", "value at risk · expected shortfall · drawdown"),
    ("market-dynamics", "VIII", "Market Dynamics", "microstructure · impact · execution"),
    ("computational-intelligence", "IX", "Computational Intelligence", "classification · hidden Markov models"),
    ("research-methodology", "X", "Research Methodology", "multiple testing · walk-forward · deflation"),
]


def main(font_dir):
    fonts = Path(font_dir)
    head = Face(fonts / "Inter.ttf", wght=600, opsz=32)
    body = Face(fonts / "Inter.ttf", wght=400, opsz=14)
    light = Face(fonts / "Inter.ttf", wght=300, opsz=32)
    mono = Face(fonts / "JBMono.ttf", wght=400)

    def wordmark(x, y, size, anchor="start"):
        """Widely spaced RHYSTIC with MATH beneath."""
        width = light.width("RHYSTIC", size, 0.34)
        left = x - width / 2 if anchor == "middle" else x
        rule = (width - mono.width("MATH", size * 0.34, 0.7)) / 2 - size * 0.35
        base = y + size * 0.62
        return (light.text("RHYSTIC", left, y, size, PLATINUM, 0.34)
                + line(left, base - size * 0.12, left + rule, base - size * 0.12, ORBITAL)
                + mono.text("MATH", left + width / 2, base, size * 0.34, ORBITAL, 0.7, "middle")
                + line(left + width - rule, base - size * 0.12, left + width, base - size * 0.12, ORBITAL))

    def hero(w, h, footer):
        cx = w / 2
        return (orbits(cx, h * 0.34, w * 0.19) + emblem(cx, h * 0.33, h * 0.52)
                + wordmark(cx, h * 0.73, h * 0.115, "middle")
                + mono.text(TAGLINE, cx, h * 0.915, h * 0.032, SILVER, 0.08, "middle") + footer)

    svg("hero.svg", 1600, 720, hero(1600, 720, ""), f"Rhystic Math. {TAGLINE}")
    svg("social-preview.svg", 1280, 640, hero(1280, 640, ""), f"Rhystic Math. {TAGLINE}")
    svg("wordmark.svg", 900, 240, emblem(120, 120, 180) + wordmark(260, 130, 76), "Rhystic Math")

    for slug, numeral, title, topics in DIVISIONS:
        art = (orbits(1060, 100, 110) + emblem(1060, 100, 150)
               + rect(0, 0, 6, 200, ORBITAL)
               + mono.text(f"DIVISION {numeral}", 56, 60, 18, ORBITAL, 0.24)
               + head.text(title, 54, 122, 52, PLATINUM, -0.015)
               + mono.text(topics, 56, 164, 18, SILVER))
        svg(f"divisions/{slug}.svg", 1200, 200, art, f"Division {numeral}: {title}")

    def box(x, y, w, h, title, sub="", accent=False):
        out = rect(x, y, w, h, DEEP if accent else GRAPHITE, ORBITAL if accent else DEEP, 6)
        out += head.text(title, x + w / 2, y + (h / 2 - 4 if sub else h / 2 + 7), 19, PLATINUM, 0, "middle")
        if sub:
            out += mono.text(sub, x + w / 2, y + h / 2 + 22, 13, SILVER, 0, "middle")
        return out

    def header(kicker, title):
        return emblem(1130, 62, 84) + mono.text(kicker, 48, 50, 15, ORBITAL, 0.24) + head.text(title, 46, 92, 32, PLATINUM)

    arch = header("ARCHITECTURE", "One implementation, several surfaces")
    for i, (t, s) in enumerate((("Python", "import rhystic_math"), ("Command line", "rhystic-check"), ("MCP server", "rhystic-mcp"), ("Compatibility", "qtmath"))):
        x = 48 + i * 282
        arch += box(x, 130, 258, 80, t, s) + arrow(x + 129, 210, x + 129, 258)
    arch += rect(48, 260, 1104, 190, "none", ORBITAL, 8) + mono.text("TEN RESEARCH DIVISIONS", 600, 290, 14, ORBITAL, 0.24, "middle")
    for i, (_, numeral, title, _t) in enumerate(DIVISIONS):
        x, y = 68 + (i % 5) * 214, 306 + (i // 5) * 66
        arch += rect(x, y, 204, 56, GRAPHITE, DEEP, 4) + mono.text(numeral, x + 102, y + 21, 13, ORBITAL, 0, "middle")
        arch += body.text(title, x + 102, y + 43, 14, PLATINUM, 0, "middle")
    arch += arrow(600, 450, 600, 488) + box(300, 490, 600, 76, "Implementations", "_inherited (upstream, audited) · native (Rhystic)", True)
    svg("diagrams/architecture.svg", 1200, 600, arch, "Rhystic Math architecture")

    pipe = header("METHOD", "Research pipeline")
    stages = (("Question", "hypothesis"), ("Derivation", "assumptions"), ("Implementation", "tests"),
              ("Verification", "independent check"), ("Experiment", "seeded, counted"), ("Record", "status label"))
    for i, (t, s) in enumerate(stages):
        x = 48 + i * 188
        pipe += box(x, 150, 164, 96, t, s, i == 3)
        if i < 5:
            pipe += arrow(x + 164, 198, x + 188, 198)
    pipe += line(1070, 246, 1070, 296, ORBITAL) + line(1070, 296, 130, 296, ORBITAL) + arrow(130, 296, 130, 248)
    pipe += mono.text("failures and null results are recorded, then feed the next question", 600, 328, 15, SILVER, 0, "middle")
    svg("diagrams/research-pipeline.svg", 1200, 360, pipe, "Research pipeline")

    mcp = header("INTEGRATION", "Model Context Protocol")
    mcp += box(48, 170, 260, 110, "AI client", "asks in plain words") + box(470, 170, 260, 110, "rhystic-mcp", "182 tools · stdio", True)
    mcp += box(892, 170, 260, 110, "rhystic_math", "library functions")
    mcp += arrow(308, 205, 470, 205) + arrow(470, 248, 308, 248) + arrow(730, 205, 892, 205) + arrow(892, 248, 730, 248)
    mcp += mono.text("tools/call", 389, 193, 13, SILVER, 0, "middle") + mono.text("result", 389, 270, 13, SILVER, 0, "middle")
    mcp += mono.text("arguments", 811, 193, 13, SILVER, 0, "middle") + mono.text("value", 811, 270, 13, SILVER, 0, "middle")
    mcp += mono.text("runs locally · no API key required by the server", 600, 340, 15, SILVER, 0, "middle")
    svg("diagrams/mcp.svg", 1200, 380, mcp, "How an AI client calls Rhystic Math")

    ai = header("AI INTEGRATION", "Any model, one set of functions")
    clients = (("MCP clients", "rhystic-mcp"), ("HTTP clients", "local REST + OpenAPI"), ("Local models", "rhystic-ai"), ("Python agents", "rhystic_math.ai.core"))
    for i, (t, s) in enumerate(clients):
        x = 48 + i * 282
        ai += box(x, 130, 258, 90, t, s) + arrow(x + 129, 220, x + 129, 274)
    ai += box(48, 276, 1104, 80, "Validation and resource limits", "schema checks · size caps · bounded loops", True)
    ai += arrow(600, 356, 600, 400) + box(300, 402, 600, 80, "rhystic_math", "one implementation per function")
    ai += mono.text("runs offline · loopback only by default · no API key required", 600, 526, 15, SILVER, 0, "middle")
    svg("diagrams/ai-integration.svg", 1200, 560, ai, "AI integration architecture")

    lab = header("RESEARCH", "Where a claim can live")
    lab += box(48, 140, 300, 84, "Library", "audited, reference checks") + box(450, 140, 300, 84, "Draft studies", "seeded, synthetic data")
    lab += box(852, 140, 300, 84, "Model sessions", "bounded, unverified")
    lab += arrow(348, 182, 450, 182) + mono.text("tested by", 399, 170, 12, SILVER, 0, "middle")
    lab += box(450, 300, 300, 84, "Review by a person", "not yet done for any item", True)
    lab += arrow(600, 224, 600, 300) + line(1002, 224, 1002, 342, ORBITAL) + arrow(1002, 342, 750, 342)
    lab += line(450, 342, 198, 342, ORBITAL) + arrow(198, 342, 198, 224)
    lab += mono.text("nothing moves into the library without review", 600, 430, 15, SILVER, 0, "middle")
    svg("diagrams/research-lab.svg", 1200, 460, lab, "Library, studies and model sessions")

    rel = header("RELATIONSHIPS", "Functions that check one another")
    for y, label, chain in ((150, "PRICING", ("black_scholes_call", "binomial_option_price", "monte_carlo_option_price")),
                            (270, "SIGNIFICANCE", ("sharpe_t_stat", "probabilistic_sharpe_ratio", "deflated_sharpe_ratio")),
                            (390, "ALLOCATION", ("ledoit_wolf_covariance", "min_variance_weights", "risk_contributions"))):
        rel += mono.text(label, 48, y - 14, 13, ORBITAL, 0.24)
        for i, name in enumerate(chain):
            x = 48 + i * 392
            rel += rect(x, y, 320, 56, GRAPHITE, DEEP, 4) + mono.text(name, x + 160, y + 35, 15, PLATINUM, 0, "middle")
            if i < 2:
                rel += arrow(x + 320, y + 28, x + 392, y + 28)
    rel += mono.text("same model, other numerics  ·  stricter hurdle at each step  ·  estimate, allocate, inspect",
                     600, 492, 15, SILVER, 0, "middle")
    svg("diagrams/function-relationships.svg", 1200, 520, rel, "How selected functions relate")

    cover = (orbits(620, 560, 300) + emblem(620, 540, 420) + wordmark(620, 150, 62, "middle")
             + mono.text("RESEARCH PUBLICATION TEMPLATE", 96, 1000, 20, ORBITAL, 0.24)
             + head.text("Title of the work", 94, 1090, 70, PLATINUM, -0.015)
             + body.text("Subtitle or research question", 96, 1150, 32, SILVER) + line(96, 1240, 1144, 1240, ORBITAL)
             + body.text("Author · Date", 96, 1300, 28, PLATINUM)
             + mono.text("status: draft · AI assistance: state it here · commit: ________", 96, 1350, 20, SILVER)
             + mono.text(TAGLINE, 620, 1640, 20, SILVER, 0.08, "middle"))
    svg("templates/publication-cover.svg", 1240, 1754, cover, "Rhystic Math publication cover template")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
