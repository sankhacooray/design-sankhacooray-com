"""Builds public/index.html (plus robots.txt and sitemap.xml) from template.html + projects.json.

Run:  python3 build.py
Everything lands in static HTML so link-preview crawlers and search engines see it.
"""
import datetime
import html
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
data = json.load(open(os.path.join(HERE, "projects.json")))
tpl = open(os.path.join(HERE, "template.html")).read()
e = html.escape

ICONS = {
    "android": ("Android", '<path fill="currentColor" d="M5.2 2.1a.4.4 0 01.55.13l.7 1.12A5 5 0 018 3.1c.55 0 1.07.09 1.55.25l.7-1.12a.4.4 0 11.68.42l-.66 1.06A4.4 4.4 0 0112.5 7H3.5a4.4 4.4 0 012.23-3.29l-.66-1.06a.4.4 0 01.13-.55zM6 5.4a.55.55 0 100 1.1.55.55 0 000-1.1zm4 0a.55.55 0 100 1.1.55.55 0 000-1.1zM3.5 8h9v4.5a1 1 0 01-1 1h-7a1 1 0 01-1-1V8z"/>'),
    "ios": ("iPhone", '<path fill="currentColor" d="M11.2 8.5c0-1.5 1.2-2.2 1.3-2.3-.7-1-1.8-1.2-2.2-1.2-.9-.1-1.8.6-2.3.6s-1.2-.5-2-.5c-1 0-2 .6-2.5 1.6-1.1 1.9-.3 4.6.8 6.1.5.7 1.1 1.6 1.9 1.5.8 0 1-.5 2-.5s1.2.5 2 .5 1.3-.8 1.8-1.5c.6-.8.8-1.6.8-1.7 0 0-1.6-.6-1.6-2.6zM9.7 4c.4-.5.7-1.2.6-1.9-.6 0-1.4.4-1.8.9-.4.4-.7 1.1-.6 1.8.7.1 1.4-.3 1.8-.8z"/>'),
    "web": ("Web", '<g fill="none" stroke="currentColor" stroke-width="1.2"><circle cx="8" cy="8" r="6"/><path d="M2 8h12M8 2c1.7 1.8 2.5 3.8 2.5 6S9.7 12.2 8 14M8 2C6.3 3.8 5.5 5.8 5.5 8s.8 4.2 2.5 6"/></g>'),
}


def plats(ps):
    return "".join(
        f'<svg class="pi pi-{k}" viewBox="0 0 16 16" role="img" aria-label="{ICONS[k][0]}"><title>{ICONS[k][0]}</title>{ICONS[k][1]}</svg>'
        for k in ps if k in ICONS)


KIND = {
    "phone": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4"><rect x="6.5" y="2.5" width="11" height="19" rx="2.2"/><path d="M10.5 18.5h3"/></svg>',
    "browser": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4"><rect x="2.5" y="4" width="19" height="16" rx="2"/><path d="M2.5 8.5h19M5.5 6.3h.01M7.8 6.3h.01"/></svg>',
    "service": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.4"><rect x="3.5" y="4" width="17" height="6.5" rx="1.6"/><rect x="3.5" y="13.5" width="17" height="6.5" rx="1.6"/><path d="M7 7.25h.01M7 16.75h.01M11 7.25h6M11 16.75h6"/></svg>',
}


def kind(p):
    if {"ios", "android"} & set(p["plat"]):
        return "phone"
    return "browser" if "web" in p["plat"] else "service"


def initials(name):
    words = [w for w in name.replace("@", " ").split() if w[0].isalnum()]
    return "".join(w[0] for w in words[:2]).upper()


def thumb_src(name):
    """WebP thumb (800w + 400w) when present beside the JPG, else the JPG itself."""
    stem = name.rsplit(".", 1)[0]
    if os.path.exists(os.path.join(HERE, "public", "thumbs", stem + ".webp")):
        return (f'src="/thumbs/{e(stem)}.webp" srcset="/thumbs/{e(stem)}-400.webp 400w, /thumbs/{e(stem)}.webp 800w" '
                f'sizes="(max-width: 600px) 92vw, 380px"')
    return f'src="/thumbs/{e(name)}"'


def card(p):
    if p.get("og") and p.get("thumb"):
        art = (f'<div class="art fallback has-thumb"><img class="local" {thumb_src(p["thumb"])} alt="{e(p["name"])}" loading="lazy" width="800" height="420">'
               f'<img class="live-og" data-og="{e(p["og"])}" alt="" width="1200" height="630"></div>')
    elif p.get("og"):
        art = (f'<div class="art fallback" aria-hidden="true">{KIND[kind(p)]}'
               f'<img class="live-og" data-og="{e(p["og"])}" alt="" width="1200" height="630"></div>')
    elif p.get("thumb"):
        art = f'<div class="art"><img {thumb_src(p["thumb"])} alt="{e(p["name"])}" loading="lazy" width="800" height="420"></div>'
    else:
        art = f'<div class="art blank" aria-hidden="true">{KIND[kind(p)]}</div>'
    if p.get("years"):
        art = art.replace('">', f'"><span class="yrs" title="Active years, from the project\'s commit history">{e(p["years"])}</span>', 1)
    parts = ""
    if p.get("parts"):
        items = "".join(f'<li>{e(x["name"])}<span>{e(x["kind"])} · <code>{e(x["repo"])}</code></span></li>' for x in p["parts"])
        names = ", ".join(x["name"] for x in p["parts"])
        parts = (f'<button class="parts" type="button" aria-label="{len(p["parts"])} parts: {e(names)}">'
                 '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linejoin="round"><path d="M12 3l9 5-9 5-9-5z"/><path d="M3 13l9 5 9-5"/></svg>'
                 f'{len(p["parts"])} parts</button><div class="pop" role="tooltip"><b>Built from</b><ul>{items}</ul></div>')
    link = ""
    if p.get("url"):
        link = f'<a class="open" href="{e(p["url"])}" target="_blank" rel="noopener">{e(p.get("urlLabel", "Open"))}</a>'
    role = data["roles"][p["role"]]
    return (f'<article class="card">{art}<div class="cbody"><div class="ctop"><h3>{e(p["name"])}</h3>'
            f'<span class="role {p["role"]}">{role}</span></div><p>{e(p["desc"])}</p>'
            f'<div class="cfoot"><span class="plats">{plats(p["plat"])}</span><span class="org">{e(p["org"])}</span>{parts}{link}</div></div></article>')


FOOTER = open(os.path.join(HERE, "footer.html")).read()
MAX_ROW = 5  # cards that fit side by side at desktop width (rule 3: no empty areas)


def head(g, small=False):
    return (f'<div class="ghead"><div><div class="ctx">{e(g["context"])}</div><h2>{e(g["title"])}</h2><p>{e(g["lede"])}</p></div></div>')


# Pack consecutive groups into rows of at most MAX_ROW cards, using as few rows as possible and keeping
# their card counts as even as possible (symmetry), so no screen shows one or two lonely cards.
from itertools import combinations
sizes = [len(g["projects"]) for g in data["groups"]]
best = None
for k in range(1, len(sizes) + 1):
    for cuts in combinations(range(1, len(sizes)), k - 1):
        bounds = [0, *cuts, len(sizes)]
        rs = [sizes[a:b] for a, b in zip(bounds, bounds[1:])]
        if any(sum(r) > MAX_ROW and len(r) > 1 for r in rs):
            continue
        score = max(sum(r) for r in rs) - min(sum(r) for r in rs)
        if best is None or score < best[0]:
            best = (score, bounds)
    if best:
        break
bounds = best[1]
rows = [data["groups"][a:b] for a, b in zip(bounds, bounds[1:])]

groups, nav = [], []
for i, row in enumerate(rows):
    last = i == len(rows) - 1
    cls = "group" + (" last" if last else "")
    if len(row) == 1:
        g = row[0]
        body = (f'    {head(g)}\n    <div class="cards" style="--n:{len(g['projects'])}">{"".join(card(p) for p in g["projects"])}</div>\n')
        groups.append(f'  <section class="{cls}" id="{g["id"]}"><div class="wrap">\n{body}  </div>\n{FOOTER if last else ""}  </section>')
    else:
        cols = " ".join(f"{len(g['projects'])}fr" for g in row)
        subs = "".join(
            f'<div class="subgroup" id="{g["id"]}" style="--n:{len(g["projects"])}">{head(g, True)}'
            f'<div class="cards">{"".join(card(p) for p in g["projects"])}</div></div>' for g in row)
        groups.append(f'  <section class="{cls} row-group"><div class="wrap"><div class="row" style="grid-template-columns:{cols}">{subs}</div></div>\n{FOOTER if last else ""}  </section>')
NAV = {"interface": "Interface", "tools": "Tools", "thinking": "Design thinking"}
for g in data["groups"]:
    nav.append(f'<a href="#{g["id"]}">{NAV.get(g["id"], g["title"])}</a>')

allp = [p for g in data["groups"] for p in g["projects"]]
live = sum(1 for p in allp if p.get("url"))

SITE = "https://design.sankhacooray.com/"

desc = ("The design hub of the sankhacooray.com network: browser studios for print, cut, engrave and labels, "
        "a PayNow link tester, share cards, and ICE design thinking.")
assert 120 <= len(desc) <= 160, len(desc)
ogdesc = ("Nine design projects, each shown as its own live share card: studios for print, cut, engrave and labels, "
          "a PayNow link tester, and the ICE design-thinking sites.")

# JSON-LD: the hub itself, the person behind it, and the nine cards as one ItemList.
# Names, links and descriptions come from projects.json so the markup cannot drift from the page.
# schema.org type (and app category, where one fits) per project — nothing here is a rating or a claim.
SCHEMA = {
    "PayNow": ("WebApplication", "FinanceApplication"),
    "meta": ("WebSite", None),
    "Pixels": ("WebApplication", "MultimediaApplication"),
    "Helix Studio": ("SoftwareApplication", "DesignApplication"),
    "Kerf Studio": ("SoftwareApplication", "DesignApplication"),
    "Tapeline Studio": ("WebApplication", "DesignApplication"),
    "Ream Studio": ("WebApplication", "BusinessApplication"),
    "Platen": ("SoftwareApplication", "DesignApplication"),
    "Design Thinking @ SL": ("WebSite", None),
}


def list_item(i, p):
    typ, cat = SCHEMA.get(p["name"], ("WebSite", None))
    item = {"@type": typ, "name": p["name"]}
    if cat:
        item["applicationCategory"] = cat
    item["url"] = p["url"]
    item["description"] = p["desc"]
    return {"@type": "ListItem", "position": i, "url": p["url"], "item": item}


linked = [p for p in allp if p.get("url")]
blocks = [
    {"@context": "https://schema.org", "@type": "WebSite",
     "name": "design — Sankha Cooray", "alternateName": "design.sankhacooray.com",
     "url": SITE, "inLanguage": "en", "description": desc},
    {"@context": "https://schema.org", "@type": "Person", "name": "Sankha Cooray",
     "url": "https://sankhacooray.com/",
     "sameAs": ["https://github.com/sankhacooray", "https://ahlab.org/people/sankha-cooray/"]},
    {"@context": "https://schema.org", "@type": "CollectionPage",
     "name": "Design by Sankha Cooray — studios, tools and apps", "url": SITE, "inLanguage": "en",
     "about": {"@type": "Person", "name": "Sankha Cooray"},
     "mainEntity": {"@type": "ItemList", "name": "Design projects",
                    "itemListOrder": "https://schema.org/ItemListUnordered",
                    "numberOfItems": len(linked),
                    "itemListElement": [list_item(i, p) for i, p in enumerate(linked, 1)]}},
]
jsonld = "\n".join('<script type="application/ld+json">%s</script>'
                   % json.dumps(b, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
                   for b in blocks)

out = (tpl.replace("{{GROUPS}}", "\n".join(groups)).replace("{{NAV}}", "".join(nav))
       .replace("{{DESC}}", e(desc)).replace("{{OGDESC}}", e(ogdesc)).replace("{{JSONLD}}", jsonld))
os.makedirs(os.path.join(HERE, "public"), exist_ok=True)
open(os.path.join(HERE, "public", "index.html"), "w").write(out)

# robots.txt + sitemap.xml. One page exists today; child pages get a <url> entry when they do.
# Cloudflare can serve a zone-level robots.txt instead, so curl the live file after deploying.
open(os.path.join(HERE, "public", "robots.txt"), "w").write(
    "# design.sankhacooray.com — the design hub of the sankhacooray.com network.\n"
    "User-agent: *\nAllow: /\n\nSitemap: %ssitemap.xml\n" % SITE)
lastmod = datetime.date.fromtimestamp(max(os.path.getmtime(os.path.join(HERE, f))
                                          for f in ("projects.json", "template.html", "build.py"))).isoformat()
open(os.path.join(HERE, "public", "sitemap.xml"), "w").write(
    '<?xml version="1.0" encoding="UTF-8"?>\n'
    '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    f'  <url><loc>{SITE}</loc><lastmod>{lastmod}</lastmod></url>\n'
    '</urlset>\n')
print("built public/index.html:", len(allp), "projects,", live, "live;",
      len(blocks), "JSON-LD blocks, robots.txt + sitemap.xml (lastmod", lastmod + ")")
