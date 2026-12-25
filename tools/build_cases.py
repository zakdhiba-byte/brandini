#!/usr/bin/env python3
"""
Études de cas : tools/cases/<slug>.html (maquettes en anglais) + tools/cases/translations.json (FR / AR)
  -> /work/<slug>.html (FR/EN) et /ar/work/<slug>.html
Appelé par build_pages.py. Images : python3 tools/build_cases.py --images "<dossier images source>"
(JPG -> WebP dans assets/img/work/, sans recadrage ; les WebP d'origine sont copiés tels quels,
dont l'animation abdullah-al-khlaifah-04.webp).
"""
import html
import json
import re
import shutil
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "tools" / "cases"
IMG = ROOT / "assets" / "img" / "work"
SMALL = 1200
TR = json.loads((SRC / "translations.json").read_text(encoding="utf-8"))
SM = {p.name[:-8] for p in IMG.glob("*-sm.webp")}

# slug, nom, image de carte, largeur, hauteur, objectif (fr, en, ar), services (fr, en, ar)
CASES = [
    ("arganok", "ARGANOK", "arganok-10", 1700, 1203,
     ("Faire d’une start-up marocaine une marque de soin internationale.",
      "Turn a Moroccan start-up into an international skincare brand.",
      "تحويل شركة ناشئة مغربية إلى علامة دولية للعناية بالبشرة."),
     ("Stratégie de marque, logo, packaging, lancement", "Brand strategy, logo, packaging, launch",
      "استراتيجية العلامة، الشعار، التغليف، الإطلاق")),
    ("rein-ace", "REIN ACE", "rein-ace-03", 1900, 1344,
     ("Ouvrir l’équitation à tous, avec un luxe discret.",
      "Open horse riding to everyone, with quiet luxury.",
      "فتح الفروسية للجميع بفخامة هادئة."),
     ("Naming, stratégie de marque, identité, sponsoring", "Naming, brand strategy, identity, sponsorship",
      "التسمية، استراتيجية العلامة، الهوية، الرعاية")),
    ("cloveria", "Cloveria", "cloveria-02", 1900, 1344,
     ("Montrer tout le métier de l’événement, pas seulement les stands.",
      "Show the whole events business, not just the stands.",
      "إظهار كل خبرة الفعاليات، لا الأجنحة فقط."),
     ("Rebranding, positionnement, identité, personal branding", "Rebranding, positioning, identity, personal branding",
      "إعادة بناء العلامة، التموضع، الهوية، العلامة الشخصية")),
    ("bylou", "byLou", "bylou-17", 1901, 1345,
     ("Un positionnement de luxe, sans la distance.",
      "A luxury positioning, without the distance.",
      "تموضع فاخر من دون مسافة."),
     ("Positionnement, stratégie, logo, photo et vidéo", "Positioning, strategy, logo, photography and video",
      "التموضع، الاستراتيجية، الشعار، التصوير والفيديو")),
    ("be-fit", "BE-FIT", "be-fit-10", 1900, 1344,
     ("Créer de zéro une salle de sport premium et accessible.",
      "Build a premium, affordable gym brand from zero.",
      "بناء علامة نادٍ رياضي راقٍ وبسعر مناسب من الصفر."),
     ("Identité complète, stratégie de lancement, conseil", "Full identity, launch strategy, consulting",
      "هوية كاملة، استراتيجية الإطلاق، الاستشارة")),
    ("somatrin-otec", "SOMATRIN / OTEC", "somatrin-otec-01", 1900, 1344,
     ("Une même exigence d’image pour deux marques industrielles.",
      "One standard of image for two industrial brands.",
      "معيار واحد للصورة لعلامتين صناعيتين."),
     ("Rebranding, repositionnement, contenus, conseil", "Rebranding, repositioning, content, consulting",
      "إعادة بناء العلامة، إعادة التموضع، المحتوى، الاستشارة")),
    ("abdullah-al-khlaifah", "Abdullah Al Khlaifah", "abdullah-al-khlaifah-02", 1501, 1061,
     ("Rendre son rôle clair au premier regard, en arabe et en anglais.",
      "Make his role clear at first sight, in Arabic and in English.",
      "توضيح دوره من النظرة الأولى، بالعربية والإنجليزية."),
     ("Marque personnelle, identité visuelle, conseil en RP", "Personal brand, visual identity, PR consulting",
      "العلامة الشخصية، الهوية البصرية، استشارة العلاقات العامة")),
    ("tamazirt", "Tamazirt", "tamazirt-03", 656, 461,
     ("Montrer la qualité de produits locaux abordables.",
      "Show the quality of affordable local products.",
      "إبراز جودة المنتجات المحلية ذات السعر المناسب."),
     ("Stratégie de marque, logo, packaging, conseil", "Branding strategy, logo, packaging, consulting",
      "استراتيجية العلامة، الشعار، التغليف، الاستشارة")),
    ("arena-ville-verte", "Arena Ville Verte", "arena-ville-verte-02", 515, 391,
     ("Une seule brochure pour des publics très différents.",
      "One brochure for very different audiences.",
      "كتيّب واحد لجماهير مختلفة جدًا."),
     ("Contenu, mise en page et design, conseil", "Content, layout and design, consulting",
      "المحتوى، الإخراج والتصميم، الاستشارة")),
]
HOME_CASES = ["arganok", "rein-ace", "cloveria"]

# Mur d'images de l'accueil : visuels au format 1,414 affichés entiers (jamais recadrés)
WALL = [["cloveria-01", "rein-ace-03", "be-fit-01"],
        ["arganok-01", "cloveria-03", "bylou-09"],
        ["somatrin-otec-06", "abdullah-al-khlaifah-01", "cloveria-10"]]


def esc(s):
    return html.escape(s, quote=True)


def tr(en, lang):
    if lang == "en" or en not in TR:
        return en
    return TR[en][0 if lang == "fr" else 1]


def txt(fr, en, ar, lang):
    """Page racine : FR + EN (affichage selon la langue). Page arabe : AR seul."""
    if lang == "ar":
        return ar
    if fr == en:
        return en
    return f'<span class="lang-fr">{fr}</span><span class="lang-en">{en}</span>'


def img_attrs(name, sizes="100vw"):
    base = f"/assets/img/work/{name}"
    if name in SM:
        return f'src="{base}.webp" srcset="{base}-sm.webp {SMALL}w, {base}.webp {widths()[name]}w" sizes="{sizes}"'
    return f'src="{base}.webp"'


_W = {}


def widths():
    if not _W:
        for f in SRC.glob("*.html"):
            for m in re.finditer(r'images/([\w-]+)\.\w+" alt="[^"]*" width="(\d+)"', f.read_text(encoding="utf-8")):
                _W[m[1]] = int(m[2])
    return _W


def meta(slug):
    raw = (SRC / f"{slug}.html").read_text(encoding="utf-8")
    val = lambda k: re.search(rf">{k}</h2><p[^>]*>(.*?)</p>", raw)[1]
    return {"desc": re.search(r'name="description" content="(.*?)"', raw)[1],
            "industry": val("Industry"), "country": val("Country")}


def card(c, lang):
    slug, name, img, w, h, obj, svc = c
    m = meta(slug)
    line = lambda s: txt(tr(s, "fr"), s, tr(s, "ar"), lang)
    return f"""        <a class="case-card" href="/work/{slug}">
          <span class="case-cover case-cover-{slug}"><img {img_attrs(img, "(max-width: 640px) 100vw, (max-width: 1000px) 50vw, 400px")} alt="{esc(name)}" width="{w}" height="{h}" loading="lazy"></span>
          <span class="case-info">
            <span class="case-sector">{line(m['industry'])} · {line(m['country'])}</span>
            <h3>{name}</h3>
            <span class="case-obj">{txt(*obj, lang)}</span>
            <span class="case-svc">{txt(*svc, lang)}</span>
            <span class="case-more">{txt("Voir l’étude de cas", "View the case study", "شاهد دراسة الحالة", lang)} <span class="arrow">→</span></span>
          </span>
        </a>"""


def cards(lang, slugs=None):
    sel = CASES if slugs is None else [c for s in slugs for c in CASES if c[0] == s]
    return "\n".join(card(c, lang) for c in sel)


def wall(lang):
    tiles = []
    for i, names in enumerate(WALL):
        sizes = "(max-width: 760px) 100vw, 67vw" if i == 0 else "(max-width: 760px) 50vw, 34vw"
        pics = "".join(f'<img {img_attrs(n, sizes)} alt="" width="1900" height="1344" loading="lazy">' for n in names)
        tiles.append(f'<span class="wall-tile wall-{i + 1}">{pics}</span>')
    label = txt("Découvrir nos réalisations", "See our work", "اكتشف أعمالنا", lang)
    return f"""  <section class="wall-section">
    <a class="wall" href="/work">{''.join(tiles)}
      <span class="btn btn-primary wall-btn"><span>{label}</span> <span class="arrow">→</span></span>
    </a>
  </section>"""


def body(slug, lang):
    raw = (SRC / f"{slug}.html").read_text(encoding="utf-8")
    b = raw[raw.index("</header>") + 9:raw.rindex("</div>\n</body>")]

    # Le reste du site fournit la charte : couleurs, polices, marges et boutons
    b = b.replace("max-width: 1184px", "max-width: var(--max)").replace("100% - 1184px", "100% - var(--max)")
    b = re.sub(r"(padding: \S+ )24px", r"\1var(--gutter)", b)
    margin = "calc(max(0px, (100% - var(--max)) / 2) + var(--gutter))"
    b = b.replace("max(24px, calc((100% - var(--max)) / 2))", margin)
    b = b.replace(f"padding: 80px var(--gutter) 72px {margin}", f"padding-block: 80px 72px; padding-inline: {margin} var(--gutter)")
    b = b.replace('<section style="background: #151c2e"', '<section style="background: #151c2e; color: #ffffff"')
    b = b.replace('style="margin: 0; font-size: 16px; font-weight: 700; color: #e3c152"', 'class="case-label"')
    b = re.sub(r'<span style="display: inline-block; border: 2px solid #e3c152[^"]*"', '<span class="case-pill"', b)
    b = re.sub(r'<span style="color: #e3c152">(.*?)</span>', r"<em>\1</em>", b)
    b = b.replace("color: #d3d7e2", "color: var(--text-soft)")
    b = b.replace("#e3c152", "var(--yellow)").replace("#151c2e", "var(--navy)")
    b = b.replace("font-family: Comfortaa, sans-serif", "font-family: var(--font-display)")
    b = b.replace("clamp(40px, 6vw, 78px)", "clamp(34px, 5.6vw, 72px)").replace("clamp(38px, 5vw, 64px)", "clamp(32px, 5vw, 64px)")
    b = b.replace("clamp(32px, 4vw, 48px)", "clamp(28px, 4vw, 48px)").replace("clamp(36px, 5vw, 60px)", "clamp(32px, 5vw, 60px)")
    b = re.sub(r'<div style="display: flex; flex-wrap: wrap; gap: 16px">\s*<a href="https://brandini.pro/contact".*?</div>',
               '<div class="case-actions"><a href="/contact" class="btn btn-primary"><span data-i18n="cta.btn"></span> <span class="arrow">→</span></a>'
               '<a href="/work" class="btn btn-ghost" data-i18n="workH.all"></a></div>', b, flags=re.S)
    if lang == "ar":
        b = re.sub(r"border-radius: (\S+) (\S+) (\S+) (\S+?)(?=[;\"])", r"border-radius: \2 \1 \4 \3", b)  # miroir RTL
        b = re.sub(r" letter-spacing: -0\.02em;?", "", b)
        b = re.sub(r"(<h[123] [^>]*?)line-height: 1\.\d+", r"\1line-height: 1.35", b)

    def image(m):
        name, alt, rest = m[1], m[2], m[3]
        alt_en = html.unescape(alt)
        a = f'alt="{esc(tr(alt_en, "ar"))}"' if lang == "ar" else f'alt="{esc(tr(alt_en, "fr"))}" data-alt-en="{esc(alt_en)}"'
        return f'{img_attrs(name)} {a}{rest}'
    b = re.sub(r'src="images/([\w-]+)\.\w+" alt="([^"]*)"()', image, b)

    def text(m):
        s = m[1]
        core = s.strip()
        if not core or core == "→":
            return m[0]
        lead, tail = s[:len(s) - len(s.lstrip())], s[len(s.rstrip()):]
        if core not in TR:
            raise SystemExit(f"Texte non traduit ({slug}) : {core}")
        return ">" + lead + txt(tr(core, "fr"), core, tr(core, "ar"), lang) + tail + "<"
    b = re.sub(r">([^<]+)<", text, b)

    i = [c[0] for c in CASES].index(slug)
    others = [CASES[(i + k) % len(CASES)][0] for k in (1, 2, 3)]
    return f"""
<div class="case">
  <nav class="case-back"><div class="container"><a href="/work"><span class="arrow">←</span> <span data-i18n="workH.all"></span></a></div></nav>
{b}
</div>

  <section class="case-next">
    <div class="container">
      <h2 class="h2" data-i18n="work.next"></h2>
      <div class="case-grid">
{cards(lang, others)}
      </div>
    </div>
  </section>
"""


def build(head, foot, version):
    n = 0
    for slug, name, img, *_ in CASES:
        d = meta(slug)["desc"]
        ti = {"fr": f"{name}, étude de cas — Brandini", "en": f"{name} case study — Brandini", "ar": f"{name} — دراسة حالة — Brandini"}
        de = {k: esc(tr(d, k)) for k in ("fr", "en", "ar")}
        marhey = ""
        if "Marhey" in (SRC / f"{slug}.html").read_text(encoding="utf-8"):
            marhey = '  <link href="https://fonts.googleapis.com/css2?family=Marhey:wght@400;600&display=swap" rel="stylesheet">\n'
        for lang, folder in (("fr", ROOT / "work"), ("ar", ROOT / "ar" / "work")):
            folder.mkdir(parents=True, exist_ok=True)
            h = head(f"work/{slug}", "work", ti["fr"], ti["en"], ti["ar"], de["fr"], de["en"], de["ar"], lang)
            h = h.replace('  <link rel="canonical"', f'  <meta property="og:image" content="https://brandini.pro/assets/img/work/{img}.webp">\n  <link rel="canonical"')
            h = h.replace("  <link rel=\"stylesheet\"", marhey + "  <link rel=\"stylesheet\"", 1)
            (folder / f"{slug}.html").write_text(h + body(slug, lang) + foot, encoding="utf-8")
            n += 1
    return n


def images(src):
    from PIL import Image
    IMG.mkdir(parents=True, exist_ok=True)
    for f in sorted(Path(src).iterdir()):
        if f.suffix not in (".jpg", ".webp"):
            continue
        im = Image.open(f)
        if f.suffix == ".webp":
            shutil.copy(f, IMG / f.name)
        else:
            im.convert("RGB").save(IMG / f"{f.stem}.webp", quality=88, method=6)
        if im.width >= 1400 and getattr(im, "n_frames", 1) == 1:
            s = im.convert("RGBA" if im.mode == "RGBA" else "RGB")
            s.resize((SMALL, round(im.height * SMALL / im.width)), Image.LANCZOS).save(IMG / f"{f.stem}-sm.webp", quality=84, method=6)


if __name__ == "__main__":
    if len(sys.argv) == 3 and sys.argv[1] == "--images":
        images(sys.argv[2])
    else:
        print("Pages : python3 tools/build_pages.py")
