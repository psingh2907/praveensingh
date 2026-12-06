"""Brand assets for the Window logo: logo SVGs, GitHub social previews,
the LinkedIn banner, the email-signature mark, and the logo on the résumé PDF.

All text is drawn as outlines (Geist, shaped with HarfBuzz) so nothing
depends on fonts being installed where the files are opened.

    python3 -m venv .venv-brand
    .venv-brand/bin/pip install fonttools uharfbuzz pymupdf pillow
    .venv-brand/bin/python scripts/brand-assets.py          # everything but the résumé
    .venv-brand/bin/python scripts/brand-assets.py resume   # add the logo to the résumé PDF

PNGs need `rsvg-convert` (brew install librsvg).
"""
import os
import subprocess
import sys
from xml.sax.saxutils import escape

import uharfbuzz as hb
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS = os.path.join(ROOT, "src/assets/og")
BRAND = os.path.join(ROOT, "brand")
RESUME = os.path.join(ROOT, "public/Praveen_Singh_Senior_React_Native_Developer.pdf")
SITE = "https://www.praveensingh.co.in"

INK, PAPER, WHITE = "#1d1d1f", "#f5f5f7", "#ffffff"
GREY, GREY_DARK = "#a1a1a6", "#6e6e73"
RED, YELLOW, GREEN = "#ff5f57", "#febc2e", "#28c840"


class Face:
    def __init__(self, file):
        path = os.path.join(FONTS, file)
        self.tt = TTFont(path)
        self.glyphs = self.tt.getGlyphSet()
        self.order = self.tt.getGlyphOrder()
        self.upm = self.tt["head"].unitsPerEm
        with open(path, "rb") as f:
            self.hb = hb.Font(hb.Face(hb.Blob(f.read())))

    def shape(self, text, tracking=0.0):
        buf = hb.Buffer()
        buf.add_str(text)
        buf.guess_segment_properties()
        hb.shape(self.hb, buf, {"kern": True, "liga": True})
        out, x = [], 0
        for info, pos in zip(buf.glyph_infos, buf.glyph_positions):
            out.append((self.order[info.codepoint], x + pos.x_offset))
            x += pos.x_advance + tracking * self.upm
        return out, x - tracking * self.upm

    def width(self, text, size, tracking=0.0):
        return self.shape(text, tracking)[1] * size / self.upm

    def path(self, text, size, x, baseline, anchor="start", tracking=0.0):
        """SVG path data for one line, baseline at `baseline`."""
        glyphs, w = self.shape(text, tracking)
        s = size / self.upm
        x0 = {"start": x, "middle": x - w * s / 2, "end": x - w * s}[anchor]
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
        for name, ox in glyphs:
            self.glyphs[name].draw(TransformPen(pen, (s, 0, 0, -s, x0 + ox * s, baseline)))
        return pen.getCommands()

    def centred(self, text, size, cx, cy, tracking=0.0):
        """Path data with the ink box centred on (cx, cy)."""
        glyphs, _ = self.shape(text, tracking)
        bp = BoundsPen(self.glyphs)
        for name, ox in glyphs:
            self.glyphs[name].draw(TransformPen(bp, (1, 0, 0, 1, ox, 0)))
        xmin, ymin, xmax, ymax = bp.bounds
        s = size / self.upm
        pen = SVGPathPen(self.glyphs, ntos=lambda v: f"{v:.2f}".rstrip("0").rstrip("."))
        tx, ty = cx - (xmin + xmax) / 2 * s, cy + (ymin + ymax) / 2 * s
        for name, ox in glyphs:
            self.glyphs[name].draw(TransformPen(pen, (s, 0, 0, -s, tx + ox * s, ty)))
        return pen.getCommands()

    def wrap(self, text, size, max_width):
        lines, line = [], ""
        for word in text.split():
            trial = f"{line} {word}".strip()
            if line and self.width(trial, size) > max_width:
                lines.append(line)
                line = word
            else:
                line = trial
        return lines + [line] if line else lines


SEMI = Face("Geist-SemiBold.ttf")
REG = Face("Geist-Regular.ttf")


# ---- the mark --------------------------------------------------------------

def mark(x=0, y=0, size=100, tile=INK, letters=WHITE, radius=22.5, buttons=True):
    """The Window mark as an SVG group, drawn in a size x size box at (x, y)."""
    if buttons:
        d = SEMI.centred("ps", 50, 50, 62, tracking=-0.04)
        dots = (f'<circle cx="20" cy="20" r="5" fill="{RED}"/>'
                f'<circle cx="33" cy="20" r="5" fill="{YELLOW}"/>'
                f'<circle cx="46" cy="20" r="5" fill="{GREEN}"/>')
    else:  # 16 and 32 px: the buttons turn to mush, so the letters grow instead
        d = SEMI.centred("ps", 60, 50, 52, tracking=-0.04)
        dots = ""
    return (f'<g transform="translate({x} {y}) scale({size / 100})">'
            f'<rect width="100" height="100" rx="{radius}" fill="{tile}"/>{dots}'
            f'<path d="{d}" fill="{letters}"/></g>')


def svg(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" '
            f'viewBox="0 0 {w} {h}" role="img" aria-label="{escape(label)}">\n{body}\n</svg>\n')


def write(path, data):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w") as f:
        f.write(data)


def png(svg_path, png_path, w, h):
    os.makedirs(os.path.dirname(png_path), exist_ok=True)
    subprocess.run(["rsvg-convert", "-w", str(w), "-h", str(h), svg_path, "-o", png_path], check=True)


def logos():
    files = {
        "praveensingh-logo": mark(),
        "praveensingh-logo-light": mark(tile=PAPER, letters=INK),
        "praveensingh-logo-square": mark(radius=0),
        "praveensingh-favicon": mark(buttons=False),
    }
    for name, body in files.items():
        p = os.path.join(BRAND, f"{name}.svg")
        write(p, svg(100, 100, body, "Praveen Singh").replace('width="100" height="100" ', "", 1))
    for name in ("praveensingh-logo", "praveensingh-logo-light"):
        for n in (512, 1024):
            png(os.path.join(BRAND, f"{name}.svg"), os.path.join(BRAND, f"{name}-{n}.png"), n, n)


def site_icons():
    """The site's icons in src/app (Next serves them and writes the <link> tags)."""
    from PIL import Image

    app = os.path.join(ROOT, "src/app")
    fav = os.path.join(BRAND, "praveensingh-favicon.svg")
    png(fav, os.path.join(app, "icon1.png"), 32, 32)  # browser tabs
    png(os.path.join(BRAND, "praveensingh-logo.svg"), os.path.join(app, "icon2.png"), 512, 512)
    png(os.path.join(BRAND, "praveensingh-logo-square.svg"), os.path.join(app, "apple-icon.png"), 180, 180)
    tmp = [os.path.join(BRAND, f".fav{n}.png") for n in (16, 32, 48)]
    for n, t in zip((16, 32, 48), tmp):
        png(fav, t, n, n)
    imgs = [Image.open(t) for t in tmp]
    imgs[2].save(os.path.join(app, "favicon.ico"), sizes=[(16, 16), (32, 32), (48, 48)], append_images=imgs[:2])
    for t in tmp:
        os.remove(t)


# ---- GitHub social previews (1280 x 640) -----------------------------------

REPOS = {
    "praveensingh": "The portfolio and blog behind www.praveensingh.co.in: Next.js, case studies and React Native write-ups.",
    "rn-on-device-ai-lab": "Apple Foundation Models and ExecuTorch behind one AI SDK call in React Native 0.87: code, raw results and failures.",
    "rn-agent-ready-lab": "Siri and App Intents calling a React Native app with its JavaScript not running: code and measurements.",
    "rn-agent-sim-lab": "Argent vs agent-device: Claude Code on a React Native 0.87 app with three planted bugs. Harness, rubric, transcripts, scores.",
    "rn-087-upgrade-lab": "Upgrading a React Native app to 0.87: what broke, how it was fixed, and Metro's measured gains.",
}


def footer(x, y, h, fill=WHITE):
    """Mark + domain, vertically centred on a band of height h starting at y."""
    m = 56
    # light tile: a dark tile vanishes on the dark card
    return (mark(x, y + (h - m) / 2, m, tile=PAPER, letters=INK)
            + f'<path d="{SEMI.path("praveensingh.co.in", 28, x + m + 18, y + h / 2 + 10, tracking=-0.01)}" fill="{fill}"/>')


def social_preview(repo, description):
    W, H, PAD = 1280, 640, 80
    parts = [f'<rect width="{W}" height="{H}" fill="{INK}"/>',
             f'<circle cx="{PAD + 12}" cy="{PAD + 12}" r="12" fill="{RED}"/>',
             f'<circle cx="{PAD + 48}" cy="{PAD + 12}" r="12" fill="{YELLOW}"/>',
             f'<circle cx="{PAD + 84}" cy="{PAD + 12}" r="12" fill="{GREEN}"/>']
    size = 76
    while SEMI.width(repo, size, -0.03) > W - 2 * PAD:
        size -= 2
    y = 250
    parts.append(f'<path d="{REG.path("psingh2907 /", 32, PAD, y - size - 8)}" fill="{GREY}"/>')
    parts.append(f'<path d="{SEMI.path(repo, size, PAD, y, tracking=-0.03)}" fill="{WHITE}"/>')
    for i, line in enumerate(REG.wrap(description, 34, W - 2 * PAD)[:3]):
        parts.append(f'<path d="{REG.path(line, 34, PAD, y + 70 + i * 48)}" fill="{GREY}"/>')
    parts.append(footer(PAD, H - PAD - 64, 64))
    return svg(W, H, "".join(parts), f"psingh2907/{repo}")


def github():
    for repo, text in REPOS.items():
        p = os.path.join(BRAND, "github", f"{repo}.svg")
        write(p, social_preview(repo, text))
        png(p, p.replace(".svg", ".png"), 1280, 640)
        os.remove(p)


# ---- LinkedIn banner (1584 x 396) -------------------------------------------
# The profile photo covers the lower left (about 0-480 px across on desktop,
# and the centre-left on phones), so everything sits on the right.

def linkedin():
    W, H, R = 1584, 396, 1584 - 96
    m = 112
    title = "Senior React Native Engineer"
    sub = "iOS and Android · offline-first apps · open source: Bareship"
    title_w = SEMI.width(title, 46, -0.02)
    block_left = R - max(title_w, REG.width(sub, 26))
    parts = [f'<rect width="{W}" height="{H}" fill="{INK}"/>',
             mark(block_left - m - 40, (H - m) / 2 - 6, m, tile=PAPER, letters=INK),
             f'<path d="{SEMI.path(title, 46, R, 170, "end", -0.02)}" fill="{WHITE}"/>',
             f'<path d="{REG.path(sub, 26, R, 214, "end")}" fill="{GREY}"/>',
             f'<path d="{SEMI.path("praveensingh.co.in", 30, R, 270, "end", -0.01)}" fill="#2997ff"/>']
    p = os.path.join(BRAND, "linkedin-banner.svg")
    write(p, svg(W, H, "".join(parts), "Praveen Singh, Senior React Native Engineer"))
    png(p, os.path.join(BRAND, "linkedin-banner.png"), W, H)
    os.remove(p)


# ---- email signature --------------------------------------------------------
# Mail apps want a hosted PNG, not SVG, so the mark is served from the site.

def email():
    p = os.path.join(BRAND, "praveensingh-logo.svg")
    png(p, os.path.join(ROOT, "public/brand/mark-96.png"), 96, 96)


# ---- résumé -------------------------------------------------------------------

def resume():
    import pymupdf

    doc = pymupdf.open(RESUME)
    page = doc[0]
    if any(SITE in (l.get("uri") or "") and l["from"].x0 < 100 for l in page.get_links()):
        print("résumé already has the logo")
        return
    # MuPDF's own SVG reader drops parts of the mark; librsvg gets it right
    vector = subprocess.run(["rsvg-convert", "-f", "pdf", os.path.join(BRAND, "praveensingh-logo.svg")],
                            check=True, capture_output=True).stdout
    pdf = pymupdf.open("pdf", vector)
    # top left, level with the name, inside the 40 pt margin
    box = pymupdf.Rect(40, 26, 40 + 34, 26 + 34)
    page.show_pdf_page(box, pdf, 0)
    page.insert_link({"kind": pymupdf.LINK_URI, "from": box, "uri": SITE + "/"})
    tmp = RESUME + ".tmp"
    doc.save(tmp, garbage=3, deflate=True)
    doc.close()
    os.replace(tmp, RESUME)
    print("résumé updated")


if __name__ == "__main__":
    if sys.argv[1:] == ["resume"]:
        resume()
    else:
        logos()
        site_icons()
        github()
        linkedin()
        email()
        print("brand assets written")
