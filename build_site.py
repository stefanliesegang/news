#!/usr/bin/env python3
"""Baut die komplette Website aus news/*.md nach _site/.

Die Tagesdateien bleiben unverändert, die URLs auch (news/<Dateiname>.html).
Schlagzeile: Eintrag in headlines.json ("JJJJ-MM-TT": "..."), sonst die "# Überschrift"
der Tagesdatei, sofern sie nicht nur "KI-News - Datum" lautet, sonst die Themen des Tages.
"""
import datetime as dt, html, json, math, os, re, shutil
from collections import Counter
from pathlib import Path
from urllib.parse import quote, urlsplit
import markdown

BASE = (os.environ.get("SITE_URL") or "https://stefanliesegang.github.io/news").rstrip("/") + "/"
NAME = "KI-News"
CLAIM = "KI in Industrie, Modellen und Automotive"
OUT = Path(os.environ.get("OUT", "_site"))
MON = "Januar Februar März April Mai Juni Juli August September Oktober November Dezember".split()
WD = "Montag Dienstag Mittwoch Donnerstag Freitag Samstag Sonntag".split()
DESK = {"ind": "Industrie", "mod": "Modelle", "auto": "Automotive"}
# Thema: (Ressort, Suchmuster)
TOPICS = {
    "Wartung": ("ind", r"Predictive Maintenance|(vorausschauend|prädiktiv)\w* (Wartung|Instandhaltung)"),
    "KI-Agenten": ("ind", r"Agenten|Agentic|agentisch"),
    "Physical AI": ("ind", r"Physical[ -]AI|physische KI"),
    "Siemens": ("ind", r"Siemens"),
    "OpenAI": ("mod", r"OpenAI|ChatGPT|\bGPT-"),
    "Anthropic": ("mod", r"Anthropic|Claude"),
    "Google": ("mod", r"Google|Gemini|DeepMind"),
    "Mistral": ("mod", r"Mistral"),
    "Nvidia": ("mod", r"Nvidia"),
    "DeepSeek": ("mod", r"DeepSeek"),
    "Tesla": ("auto", r"Tesla"),
    "Mercedes": ("auto", r"Mercedes"),
    "BMW": ("auto", r"\bBMW\b"),
    "Volkswagen": ("auto", r"Volkswagen|\bVW\b|Cariad"),
    "Robotaxi": ("auto", r"Robotaxi"),
    "Waymo": ("auto", r"Waymo"),
}
esc = html.escape


def plain(s):
    s = re.sub(r"\(?\[([^\]]*)\]\([^)]*\)[,;]?\)?", "", s)
    return re.sub(r"\s+([.,;:])", r"\1", re.sub(r"\s+", " ", re.sub(r"[*_`]", "", s))).strip()


def show(t):
    """Große Überschrift: "KI-Modelle" nicht am Bindestrich umbrechen."""
    return re.sub(r"\bKI-(\w+)", r'<span style="white-space:nowrap">KI-\1</span>', esc(t))


def cut(s, n):
    return s if len(s) <= n else s[:n].rsplit(" ", 1)[0].rstrip(" ,;:–-") + " …"


def desk(h):
    for k, r in (("auto", "automotive"), ("ind", "industrie|prozess"), ("mod", "method|technolog"), ("trend", "trend")):
        if re.search(r, h, re.I):
            return k
    return ""


def domain(u):
    return re.sub(r"^www\.", "", urlsplit(u).netloc)


def load():
    days = []
    for p in Path("news").glob("*.md"):
        m = re.search(r"\d{4}-\d{2}-\d{2}", p.name)
        if not m:
            continue
        raw = p.read_text(encoding="utf-8")
        h1 = re.search(r"\A\s*# +(.*)", raw)
        h1 = plain(h1[1]) if h1 else ""
        body = re.sub(r"\A\s*# .*\n", "", raw, count=1)
        parts = re.split(r"^## +(.*)$", body, flags=re.M)
        secs = [("", parts[0])] + list(zip(parts[1::2], parts[2::2]))
        d = {"date": dt.date.fromisoformat(m[0]), "stem": p.stem, "secs": secs, "desks": {}, "trend": "", "intro": "",
             "h1": "" if re.match(r"KI-(News|Nachrichten|Tages)", h1) else h1}
        for h, t in secs:
            k = desk(h)
            if k in DESK:
                d["desks"][k] = [x.strip() for x in re.findall(r"^[-*] +(.+)$", t, re.M)]
            elif k == "trend":
                d["trend"] = plain(t)
            elif not d["intro"]:
                d["intro"] = re.sub(r"^Einleitung:\s*", "", plain(re.sub(r"^(#|---).*$", "", t, flags=re.M)))
        txt = re.sub(r"\]\([^)]*\)", "]", body)
        d["hits"] = {k: len(re.findall(r, txt, re.I)) for k, (_, r) in TOPICS.items()}
        d["links"] = list(dict.fromkeys(re.findall(r"\]\((https?://[^\s)]+)\)", body)))
        days.append(d)
    days.sort(key=lambda d: (d["date"], "Update" in d["stem"]))
    return days


def titles(days):
    try:
        manual = json.loads(Path("headlines.json").read_text(encoding="utf-8"))
    except FileNotFoundError:
        manual = {}
    df = Counter(k for d in days for k, v in d["hits"].items() if v)
    for d in days:
        rank = sorted((k for k, v in d["hits"].items() if v),
                      key=lambda k: -(1 + math.log(d["hits"][k])) * math.log(1.15 * len(days) / df[k]))[:3]
        d["long"] = f"{d['date'].day}. {MON[d['date'].month-1]} {d['date'].year}"
        auto = (", ".join(rank[:-1]) + " und " + rank[-1]) if len(rank) > 1 else "".join(rank) or "Tagesüberblick"
        d["title"] = manual.get(d["date"].isoformat()) or d["h1"] or auto + (" (Update)" if "Update" in d["stem"] else "")
        d["desc"] = cut(d["intro"] or d["trend"], 155)
        d["url"] = "news/" + quote(d["stem"]) + ".html"
        d["topics"] = [k for k, v in d["hits"].items() if v]


def page(title, desc, path, body, root, ld, image=None, kind="website", search=""):
    img = f'<meta property="og:image" content="{BASE}{image}"><meta property="og:image:width" content="1200"><meta property="og:image:height" content="630"><meta name="twitter:card" content="summary_large_image">' if image else '<meta name="twitter:card" content="summary">'
    data = json.dumps(ld, ensure_ascii=False).replace("<", "\\u003c")
    return f"""<!DOCTYPE html>
<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{esc(title)}</title>{search}
<meta name="description" content="{esc(desc)}"><link rel="canonical" href="{BASE}{path}">
<meta property="og:type" content="{kind}"><meta property="og:locale" content="de_DE"><meta property="og:site_name" content="{NAME}"><meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(desc)}"><meta property="og:url" content="{BASE}{path}">{img}
<link rel="alternate" type="application/rss+xml" title="{NAME}" href="{root}feed.xml"><link rel="preload" href="{root}assets/archivo.woff2" as="font" type="font/woff2" crossorigin><link rel="stylesheet" href="{root}assets/style.css">
<script type="application/ld+json">{data}</script></head><body>
<a class="skip" href="#inhalt">Zum Inhalt</a>
<div class="top"><div class="w"><a class="brand" href="{root}index.html">{NAME}</a><a href="{root}index.html#radar">Themenradar</a><a href="{root}index.html#archiv">Archiv</a><a href="{root}feed.xml">RSS</a></div></div>
{body}
<footer><div class="w"><p>Ein Projekt von <a href="https://github.com/stefanliesegang">Stefan Liesegang</a>. Die Zusammenfassungen entstehen automatisiert mit KI aus öffentlich zugänglichen Quellen. Maßgeblich ist immer die verlinkte Quelle.</p></div></footer>
</body></html>"""


def render_md(t):
    t = re.sub(r"<(?!https?://)", "&lt;", t)
    h = markdown.markdown(t, extensions=["sane_lists", "tables"])
    def link(m):
        u, label = html.unescape(m[1]), m[2]
        if not u.startswith(("http://", "https://")):
            return label
        name = domain(u) if label.strip() in ("Quelle", "Source", "") else label
        return f'<a class="src" href="{esc(u)}" rel="noopener">{name}</a>'
    return re.sub(r'<a href="([^"]*)"[^>]*>(.*?)</a>', link, h, flags=re.S)


def day_page(d, prev, nxt):
    out = []
    for h, t in d["secs"]:
        k, title = desk(h), esc(re.sub(r"^\d+\.\s*", "", h))
        inner = render_md(t)
        if k == "trend":
            out.append(f'<section class="trend"><h2>{title}</h2>{inner}</section>')
        else:
            out.append((f'<h2 class="{k}">{title}</h2>' if h else "") + inner)
    src = Counter(domain(u) for u in d["links"])
    srcs = "".join(f"<li><a href=\"{esc(next(u for u in d['links'] if domain(u) == s))}\" rel=\"noopener\">{esc(s)}</a></li>" for s in src)
    words = sum(len(plain(t).split()) for _, t in d["secs"])
    pn = "".join(f'<a href="../{x["url"]}"><span>{lab}, {x["long"]}</span>{esc(x["title"])}</a>' if x else "<div></div>"
                 for x, lab in ((prev, "Vorherige Ausgabe"), (nxt, "Nächste Ausgabe")))
    body = f"""<main class="w" id="inhalt"><div class="day"><article><header><p class="meta"><time datetime="{d['date']}">{WD[d['date'].weekday()]}, {d['long']}</time> · {max(1, round(words/200))} Min. Lesezeit · {len(d['links'])} Quellen</p><h1>{show(d['title'])}</h1></header><div class="txt">{''.join(out)}</div></article>
<aside><h2>Quellen dieser Ausgabe</h2><ul>{srcs or '<li><p>Keine Quellen verlinkt</p></li>'}</ul></aside></div><nav class="pn" aria-label="Weitere Ausgaben">{pn}</nav></main>"""
    og = f"og/{d['date']}{'-update' if 'Update' in d['stem'] else ''}.png"
    me = {"@type": "Person", "name": "Stefan Liesegang", "url": "https://github.com/stefanliesegang"}
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": d["title"], "description": d["desc"], "inLanguage": "de",
          "datePublished": str(d["date"]), "image": BASE + og, "mainEntityOfPage": BASE + d["url"], "publisher": me,
          "about": d["topics"], "citation": d["links"]}
    return og, page(f"{d['title']} | {NAME} {d['date']:%d.%m.%Y}", d["desc"], d["url"], body, "../", ld, og, "article")


def strip(days, k):
    """Ein Strich je Ausgabe; zusammenhängende Treffer werden zu einem Pfad gebündelt."""
    y = "".join(f"M{i} 0h.72v20h-.72z" for i, d in enumerate(days) if d["hits"][k])
    o = "".join(f"M{i} 8h.72v4h-.72z" for i, d in enumerate(days) if not d["hits"][k])
    return f'<svg viewBox="0 0 {len(days)} 20" preserveAspectRatio="none" aria-hidden="true"><path class="o" d="{o}"/><path class="y" d="{y}"/></svg>'


def home(days):
    new, n = days[-1], len(days)
    cnt = lambda ds, k: sum(1 for d in ds if d["hits"][k])
    a, b = days[-30:], days[-60:-30]
    up = max(TOPICS, key=lambda k: cnt(a, k) - cnt(b, k))
    radar = ""
    for g, gn in DESK.items():
        radar += f'<p class="grp {g}">{gn}</p>'
        for k in sorted((k for k in TOPICS if TOPICS[k][0] == g), key=lambda k: -cnt(days, k)):
            radar += f'<button type="button" class="row {g}" aria-pressed="false" data-t="{k}" aria-label="{k}: in {cnt(days,k)} von {n} Ausgaben. Archiv filtern"><span>{k}</span>{strip(days, k)}<b>{cnt(days,k)}</b></button>'
    desks = ""
    for g, gn in DESK.items():
        li = ""
        for b_ in new["desks"].get(g, [])[:3]:
            m = re.match(r"\*\*(.+?)\*\*:?\s*(.*)", b_)
            head, rest = (m[1].rstrip(":"), m[2]) if m else ("", b_)
            u = re.search(r"\]\((https?://[^\s)]+)\)", b_)
            li += f"<li>{f'<strong>{esc(head)}</strong>' if head else ''}{esc(cut(plain(rest), 190))}" + (f'<small><a href="{esc(u[1])}" rel="noopener">{esc(domain(u[1]))}</a></small>' if u else "") + "</li>"
        desks += f'<section class="{g}"><h2>{gn}</h2><ul>{li}</ul></section>'
    arch, cur = "", None
    for d in reversed(days):
        m = (d["date"].year, d["date"].month)
        if m != cur:
            opened = " open" if (new["date"].year * 12 + new["date"].month) - (m[0] * 12 + m[1]) < 2 else ""
            arch += ("</ul></details>" if cur else "") + f'<details{opened}><summary>{MON[m[1]-1]} {m[0]}</summary><ul class="list">'
            cur = m
        arch += f'<li data-t="{"|".join(d["topics"])}"><time datetime="{d["date"]}">{d["date"]:%d.%m.%Y}</time><div><a href="{d["url"]}">{esc(d["title"])}</a><p>{esc(d["desc"])}</p></div></li>'
    arch += "</ul></details>"
    body = f"""<main id="inhalt"><div class="hero"><section class="lead"><p class="meta">{WD[new['date'].weekday()]}, {new['long']}</p><h1><a href="{new['url']}">{show(new['title'])}</a></h1><p>{esc(new['trend'] or new['intro'])}</p><a class="go" href="{new['url']}">Ausgabe lesen</a></section>
<section class="radar" id="radar"><h2>{up} legt am stärksten zu</h2><p>In {cnt(a,up)} der letzten 30 Ausgaben genannt, in den 30 davor waren es {cnt(b,up)}. Jeder farbige Strich ist eine Ausgabe, in der das Thema vorkommt. Ein Klick filtert das Archiv. Seit September sind die Ausgaben deutlich kürzer, daher nennen sie weniger Themen.</p>{radar}<div class="ax"><span>{MON[days[0]['date'].month-1]} {days[0]['date'].year}</span><span>{MON[new['date'].month-1]} {new['date'].year}</span></div></section></div>
<div class="desks">{desks}</div>
<section class="w arch" id="archiv"><h2>Alle {n} Ausgaben</h2><div class="find"><input id="q" type="search" placeholder="Firma, Thema oder Datum" aria-label="Archiv durchsuchen"><button id="x" type="button" hidden>Filter aufheben</button></div><p class="meta" id="c" role="status"></p>{arch}</section></main>
<script>{{const q=document.getElementById('q'),x=document.getElementById('x'),c=document.getElementById('c'),R=[...document.querySelectorAll('.row')],L=[...document.querySelectorAll('.list li')],D=[...document.querySelectorAll('details')],O=D.map(d=>d.open);let t='';const S=L.map(l=>l.textContent.toLowerCase()+' '+l.dataset.t.toLowerCase());
const f=()=>{{const s=q.value.trim().toLowerCase(),on=!!(s||t);let n=0;L.forEach((l,i)=>{{const ok=(!t||l.dataset.t.split('|').includes(t))&&S[i].includes(s);l.hidden=!ok;n+=ok}});D.forEach((d,i)=>{{d.hidden=!d.querySelector('li:not([hidden])');d.open=on||O[i]}});R.forEach(r=>r.setAttribute('aria-pressed',r.dataset.t===t));x.hidden=!on;c.textContent=on?n+(n===1?' Ausgabe':' Ausgaben')+(t?' zu '+t:''):''}};
q.addEventListener('input',f);x.addEventListener('click',()=>{{t='';q.value='';f();q.focus()}});R.forEach(r=>r.addEventListener('click',()=>{{t=t===r.dataset.t?'':r.dataset.t;f();if(t)document.getElementById('archiv').scrollIntoView({{behavior:matchMedia('(prefers-reduced-motion:reduce)').matches?'auto':'smooth'}})}}))}}</script>"""
    desc = f"Tägliche KI-News auf Deutsch: {CLAIM}. {n} Ausgaben mit Quellen, Themenradar und Archiv."
    ld = {"@context": "https://schema.org", "@type": "WebSite", "name": NAME, "url": BASE, "inLanguage": "de", "description": desc}
    search = '<meta name="claude:search" content="Deutschsprachige KI-News-Website mit Tagesaufmacher, Themenradar über alle Ausgaben, drei farbigen Ressorts und durchsuchbarem Archiv.">'
    return page(f"{NAME}: {CLAIM}", desc, "", body, "", ld, f"og/{new['date']}.png", search=search)


def og_image(d, days, path):
    from PIL import Image, ImageDraw, ImageFont
    im = Image.new("P", (1200, 630)); im.putpalette([255,255,255, 12,13,14, 189,55,0, 27,63,224, 0,107,94, 255,255,255])
    g = ImageDraw.Draw(im); F = lambda s: ImageFont.truetype("assets/archivo-og.ttf", s)
    for size in (84, 74, 64, 56, 48):
        lines, cur = [], ""
        for w in d["title"].split():
            if g.textlength((cur + " " + w).strip(), F(size)) > 1070: lines.append(cur); cur = w
            else: cur = (cur + " " + w).strip()
        lines.append(cur)
        if len(lines) <= 3: break
    g.text((64, 52), f"{NAME}  {d['long']}", 1, F(34))
    for i, l in enumerate(lines): g.text((64, 130 + i * size * 1.1), l, 1, F(size))
    for i, (k, n) in enumerate(DESK.items()):
        g.rectangle((i * 400, 490, i * 400 + 400, 630), 2 + i)
        g.text((i * 400 + (64 if not i else 36), 538), n, 5, F(36))
    im.save(path, optimize=True)


def main():
    days = load(); titles(days)
    shutil.rmtree(OUT, ignore_errors=True)
    for s in ("news", "og"): (OUT / s).mkdir(parents=True)
    shutil.copytree("assets", OUT / "assets", ignore=shutil.ignore_patterns("*.ttf"))
    for i, d in enumerate(days):
        og, h = day_page(d, days[i-1] if i else None, days[i+1] if i + 1 < len(days) else None)
        (OUT / "news" / (d["stem"] + ".html")).write_text(h, encoding="utf-8")
        og_image(d, days, OUT / og)
    (OUT / "index.html").write_text(home(days), encoding="utf-8")
    urls = f"<url><loc>{BASE}</loc><lastmod>{days[-1]['date']}</lastmod></url>" + "".join(f"<url><loc>{BASE}{d['url']}</loc><lastmod>{d['date']}</lastmod></url>" for d in days)
    (OUT / "sitemap.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>', encoding="utf-8")
    items = "".join(f"<item><title>{esc(d['title'])}</title><link>{BASE}{d['url']}</link><guid>{BASE}{d['url']}</guid><pubDate>{d['date']:%d} {'Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec'.split()[d['date'].month-1]} {d['date'].year} 05:30:00 +0000</pubDate><description>{esc(d['desc'])}</description></item>" for d in reversed(days[-30:]))
    (OUT / "feed.xml").write_text(f'<?xml version="1.0" encoding="UTF-8"?><rss version="2.0"><channel><title>{NAME}</title><link>{BASE}</link><description>{CLAIM}</description><language>de</language>{items}</channel></rss>', encoding="utf-8")
    print(f"{len(days)} Ausgaben gebaut, {len({d['title'] for d in days})} verschiedene Titel")


if __name__ == "__main__":
    main()
