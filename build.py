#!/usr/bin/env python3
"""Build the SIESTA website.

Reads content/site.yml (shared data) and content/<lang>.yml (texts),
and writes a static site to _site/: one folder per language
(_site/en/, _site/es/, _site/it/) plus assets.

Usage:
    pip install pyyaml
    python3 build.py            # build into _site/
    python3 build.py --serve    # build and preview at http://localhost:8000
"""

import html
import shutil
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parent
CONTENT = ROOT / "content"
ASSETS = ROOT / "assets"
OUT = ROOT / "_site"

PAGES = ["index", "research", "publications", "talks", "team", "contact"]
NAV_KEYS = {"index": "home", "research": "research", "publications": "publications",
            "talks": "talks", "team": "team", "contact": "contact"}


def e(text):
    """Escape text for HTML."""
    return html.escape(str(text), quote=True)


def load(name):
    """Read a YAML file; on a syntax error, explain where and stop."""
    try:
        with open(CONTENT / name, encoding="utf-8") as f:
            return yaml.safe_load(f)
    except yaml.YAMLError as err:
        mark = getattr(err, "problem_mark", None)
        where = f" near line {mark.line + 1}" if mark else ""
        print(f"\nERROR: content/{name} is not valid YAML{where}.\n"
              "  Usual causes: wrong indentation (each level is 2 spaces; list items "
              "start with '  - ' like the ones above them), a tab instead of spaces, "
              "or a text containing ': ' without quotes.\n"
              f"  Details: {err}\n")
        sys.exit(1)


def fill_missing(ref, target, path, lang, extra_ok=False):
    """Copy keys missing in a translation from the default language, with a warning."""
    for k, v in ref.items():
        p = f"{path}.{k}" if path else str(k)
        if k not in target or target[k] is None:
            print(f"WARNING: '{p}' is missing in content/{lang}.yml (using the default language)")
            target[k] = v
        elif isinstance(v, dict) and isinstance(target[k], dict):
            fill_missing(v, target[k], p, lang)
    for k in target:
        if k not in ref:
            p = f"{path}.{k}" if path else str(k)
            print(f"WARNING: '{p}' in content/{lang}.yml does not exist in the default language "
                  "(typo in the key?)")


def check_ids(site, texts, default):
    """Every talk, publication and member in site.yml needs its texts in the default language."""
    t = texts[default]
    checks = [("talks", "talks.messages", t["talks"]["messages"]),
              ("publications", "publications.results", t["publications"]["results"]),
              ("members", "team.members", t["team"]["members"])]
    for section, where, texts_by_id in checks:
        for item in site.get(section) or []:
            if item.get("id") not in texts_by_id:
                print(f"WARNING: {section} id '{item.get('id')}' in content/site.yml has no "
                      f"'{where}.{item.get('id')}' in content/{default}.yml")


def check_files(site):
    """Warn about photos or slides named in site.yml that are not in assets/."""
    for m in site.get("members") or []:
        if m.get("photo") and not (ASSETS / "img" / "team" / m["photo"]).exists():
            print(f"WARNING: photo '{m['photo']}' of {m['name']} is not in assets/img/team/")
    for talk in site.get("talks") or []:
        if talk.get("slides") and not (ASSETS / "talks" / talk["slides"]).exists():
            print(f"WARNING: slides '{talk['slides']}' of talk '{talk['id']}' are not in assets/talks/")


def key_paths(obj, prefix=""):
    """All key paths of a nested dict (lists are treated as leaves)."""
    paths = set()
    if isinstance(obj, dict):
        for k, v in obj.items():
            p = f"{prefix}.{k}" if prefix else str(k)
            paths.add(p)
            paths |= key_paths(v, p)
    return paths


# --------------------------------------------------------------------------
# Page frame
# --------------------------------------------------------------------------

def frame(site, texts, lang, page, title, body, extra_head="", extra_scripts=""):
    t = texts[lang]
    langs = site["languages"]
    draft = site.get("draft", False)

    nav_items = []
    for p in PAGES:
        label = t["nav"][NAV_KEYS[p]]
        current = ' aria-current="page"' if p == page else ""
        nav_items.append(f'<li><a href="{p}.html"{current}>{e(label)}</a></li>')

    lang_items = []
    for l in langs:
        name = texts[l]["lang_name"]
        current = ' aria-current="true"' if l == lang else ""
        lang_items.append(
            f'<li><a href="../{l}/{page}.html" lang="{l}" hreflang="{l}"{current}>{e(l.upper())}'
            f'<span class="sr-only"> – {e(name)}</span></a></li>')

    alternates = "\n".join(
        f'<link rel="alternate" hreflang="{l}" href="../{l}/{page}.html">' for l in langs)

    robots = '<meta name="robots" content="noindex, nofollow">' if draft else ""
    banner = f'<div class="draft-banner" role="note">{e(t["common"]["draft"])}</div>' if draft else ""

    return f"""<!doctype html>
<html lang="{lang}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{robots}
<title>{e(title)}</title>
<meta name="description" content="{e(t['home']['lead'])}">
{alternates}
<link rel="icon" href="../assets/img/siesta-logo.png">
<link rel="stylesheet" href="../assets/css/style.css">
{extra_head}
</head>
<body>
<a class="skip" href="#main">{e(t['common']['skip'])}</a>
{banner}
<header class="site-header">
  <div class="wrap header-row">
    <a class="brand" href="index.html">
      <img src="../assets/img/siesta-logo.png" alt="" width="64" height="60">
      <span class="brand-text">
        <span class="brand-name">{e(site['name'])}</span>
        <span class="brand-tag">{e(t['tagline'])}</span>
      </span>
    </a>
    <nav class="lang" aria-label="{e(t['common']['language'])}">
      <ul>{''.join(lang_items)}</ul>
    </nav>
    <nav class="main-nav" aria-label="{e(t['common']['menu'])}">
      <ul>{''.join(nav_items)}</ul>
    </nav>
  </div>
</header>
<main id="main">
{body}
</main>
<footer class="site-footer">
  <div class="wrap footer-row">
    <p><strong>{e(site['name'])}</strong> · {e(site['full_name'])}</p>
    <p>{e(t['common']['footer_institutions'])}</p>
  </div>
</footer>
{extra_scripts}
</body>
</html>
"""


def page_head(eyebrow, title, lead):
    eb = f'<p class="eyebrow">{e(eyebrow)}</p>' if eyebrow else ""
    return f"""<section class="page-head">
  <div class="wrap">
    {eb}
    <h1>{e(title)}</h1>
    <p class="lead">{e(lead)}</p>
  </div>
</section>"""


def pub_item(p, result_text, key_label):
    return f"""<li class="pub">
  <span class="pub-year">{e(p['year'])}</span>
  <div class="pub-body">
    <p class="pub-title"><a href="https://doi.org/{e(p['doi'])}">{e(p['title'])}</a></p>
    <p class="pub-meta">{e(p['authors'])} · <em>{e(p['journal'])}</em></p>
    <p class="pub-result"><span class="pub-result-label">{e(key_label)}:</span> {e(result_text)}</p>
  </div>
</li>"""


# --------------------------------------------------------------------------
# Pages
# --------------------------------------------------------------------------

def build_index(site, texts, lang):
    t = texts[lang]
    h = t["home"]
    stats = "".join(
        f'<div class="stat"><p class="stat-value">{e(s["value"])}</p><p class="stat-label">{e(s["label"])}</p></div>'
        for s in h["stats"])
    about = "".join(f"<p>{e(p)}</p>" for p in h["about"])
    how = "".join(f"<li>{e(x)}</li>" for x in h["how"])
    latest = "".join(
        pub_item(p, t["publications"]["results"].get(p["id"], ""), t["publications"]["key_result"])
        for p in site["publications"][:3])
    body = f"""<section class="hero">
  <div class="wrap hero-row">
    <div class="hero-text">
      <p class="eyebrow">{e(h['eyebrow'])}</p>
      <h1>{e(h['headline'])}</h1>
      <p class="lead">{e(h['lead'])}</p>
      <div class="actions">
        <a class="btn btn-primary" href="research.html">{e(h['cta_research'])}</a>
        <a class="btn btn-ghost" href="team.html">{e(h['cta_team'])}</a>
      </div>
    </div>
    <img class="hero-logo" src="../assets/img/siesta-logo.png" alt="{e(site['name'])} – {e(site['full_name'])}" width="360" height="338">
  </div>
</section>
<section class="stats-band">
  <div class="wrap stats">{stats}</div>
</section>
<section class="section">
  <div class="wrap two-col">
    <div>
      <h2>{e(h['about_title'])}</h2>
      {about}
    </div>
    <div class="panel">
      <h2>{e(h['how_title'])}</h2>
      <ul class="ticks">{how}</ul>
    </div>
  </div>
</section>
<section class="section section-alt">
  <div class="wrap">
    <h2>{e(h['latest_title'])}</h2>
    <ol class="pubs">{latest}</ol>
    <p><a class="more" href="publications.html">{e(h['see_all'])} →</a></p>
  </div>
</section>"""
    return frame(site, texts, lang, "index", h["title"], body)


def build_research(site, texts, lang):
    t = texts[lang]
    r = t["research"]
    phases = []
    for i, ph in enumerate(r["phases"]):
        cls = "phase phase-main" if ph.get("highlight") else "phase"
        phases.append(f"""<li class="{cls}">
  <h3>{e(ph['name'])}</h3>
  <p>{e(ph['text'])}</p>
  <p class="phase-lines">{e(ph['lines'])}</p>
</li>""")
    lines = []
    for i, ln in enumerate(r["lines"], start=1):
        status = ln.get("status")
        badge = f'<span class="badge">{e(r[status])}</span>' if status else ""
        lines.append(f"""<li class="line">
  <span class="line-num" aria-hidden="true">{i}</span>
  <div>
    <h3>{e(ln['title'])} {badge}</h3>
    <p>{e(ln['text'])}</p>
  </div>
</li>""")
    body = page_head(None, r["title"], r["lead"]) + f"""
<section class="section">
  <div class="wrap">
    <h2 class="diagram-title">{e(r['diagram_title'])}</h2>
    <ol class="phases">{''.join(phases)}</ol>
    <p class="note">{e(r['diagram_note'])}</p>
  </div>
</section>
<section class="section section-alt">
  <div class="wrap">
    <h2>{e(r['lines_title'])}</h2>
    <ol class="lines">{''.join(lines)}</ol>
  </div>
</section>
<section class="section">
  <div class="wrap">
    <figure class="highlight">
      <p class="eyebrow">{e(r['highlight_title'])}</p>
      <blockquote><p>{e(r['highlight'])}</p></blockquote>
      <figcaption>{e(r['highlight_ref'])}</figcaption>
    </figure>
  </div>
</section>"""
    return frame(site, texts, lang, "research", f"{r['title']} – {site['name']}", body)


def build_publications(site, texts, lang):
    t = texts[lang]
    p = t["publications"]
    items = "".join(pub_item(x, p["results"].get(x["id"], ""), p["key_result"]) for x in site["publications"])
    body = page_head(None, p["title"], p["lead"]) + f"""
<section class="section">
  <div class="wrap"><ol class="pubs">{items}</ol></div>
</section>"""
    return frame(site, texts, lang, "publications", f"{p['title']} – {site['name']}", body)


def build_talks(site, texts, lang):
    t = texts[lang]
    k = t["talks"]
    tba = t["common"]["to_be_added"]
    pubs = {x["id"]: x for x in site["publications"]}
    cards = []
    for talk in site["talks"]:
        venue = ", ".join(v for v in [talk.get("venue"), talk.get("date")] if v) or f"[{tba}]"
        slides = (f'<a class="btn btn-ghost" href="../assets/talks/{e(talk["slides"])}">{e(k["slides"])}</a>'
                  if talk.get("slides") else "")
        paper = pubs.get(talk.get("paper"))
        based = (f'<p class="talk-meta">{e(k["based_on"])}: <a href="https://doi.org/{e(paper["doi"])}">'
                 f'{e(paper["journal"])} ({e(paper["year"])})</a></p>') if paper else ""
        cards.append(f"""<li class="card talk">
  <h2>{e(talk['title'])}</h2>
  <p>{e(k['messages'].get(talk['id'], ''))}</p>
  <p class="talk-meta">{e(k['speaker'])}: {e(talk['speaker'])} · {e(k['venue'])}: {e(venue)}</p>
  {based}
  {slides}
</li>""")
    body = page_head(None, k["title"], k["lead"]) + f"""
<section class="section">
  <div class="wrap"><ul class="cards cards-2">{''.join(cards)}</ul></div>
</section>"""
    return frame(site, texts, lang, "talks", f"{k['title']} – {site['name']}", body)


def build_team(site, texts, lang):
    t = texts[lang]
    tm = t["team"]
    insts = site["institutions"]

    # Filter buttons: one per institution key that has members, plus "other".
    used = []
    for m in site["members"]:
        key = m.get("institution") or "other"
        if key not in used:
            used.append(key)
    if "other" in used:  # "Other" goes last
        used.remove("other")
        used.append("other")
    short = {"INAF": "INAF Palermo", "CAB": "CAB", "UGR": "Granada", "IAC": "IAC",
             "UIB": "UIB", "CAB-UCM": "CAB – UCM", "other": tm["other"]}
    buttons = [f'<button type="button" class="chip" data-filter="all" aria-pressed="true">{e(tm["all"])}</button>']
    for key in used:
        buttons.append(f'<button type="button" class="chip" data-filter="{e(key)}" aria-pressed="false">'
                       f'{e(short.get(key, key))}</button>')

    cards = []
    for m in site["members"]:
        info = tm["members"].get(m["id"]) or {"topics": [], "bio": ""}
        inst_key = m.get("institution") or "other"
        inst_name = insts.get(m.get("institution"), tm["institution_tbc"])
        if m.get("photo"):
            photo = (f'<img class="photo" src="../assets/img/team/{e(m["photo"])}" '
                     f'alt="{e(tm["photo_alt"].format(name=m["name"]))}" loading="lazy">')
        else:
            photo = f'<div class="photo photo-empty" aria-hidden="true"><span>{e(m["initials"])}</span></div>'
        role = f'<p class="role">{e(tm["coordinator"])}</p>' if m.get("coordinator") else ""
        topics = "".join(f"<li>{e(x)}</li>" for x in info["topics"])
        links = []
        if m.get("email"):
            links.append(f'<a href="mailto:{e(m["email"])}">{e(tm["email"])}</a>')
        if m.get("orcid"):
            links.append(f'<a href="https://orcid.org/{e(m["orcid"])}">ORCID</a>')
        if m.get("ads"):
            links.append(f'<a href="{e(m["ads"])}">ADS</a>')
        links_html = f'<p class="links">{" · ".join(links)}</p>' if links else ""
        cards.append(f"""<li class="member" data-inst="{e(inst_key)}">
  {photo}
  <div class="member-body">
    {role}
    <h2>{e(m['name'])}</h2>
    <p class="inst">{e(inst_name)}</p>
    <p class="bio">{e(info['bio'])}</p>
    <ul class="topics">{topics}</ul>
    {links_html}
  </div>
</li>""")

    n = len(site["members"])
    body = page_head(None, tm["title"], tm["lead"]) + f"""
<section class="section">
  <div class="wrap">
    <div class="filters" role="group" aria-label="{e(tm['filter'])}" hidden>
      <span class="filters-label">{e(tm['filter'])}:</span>
      {''.join(buttons)}
    </div>
    <p class="count" aria-live="polite" data-one="{e(tm['showing_one'])}" data-many="{e(tm['showing_many'])}">{e(tm['showing_many'].format(n=n))}</p>
    <ul class="members">{''.join(cards)}</ul>
  </div>
</section>"""
    return frame(site, texts, lang, "team", f"{tm['title']} – {site['name']}", body,
                 extra_scripts='<script src="../assets/js/team.js"></script>')


def build_contact(site, texts, lang):
    t = texts[lang]
    c = t["contact"]
    email = site.get("contact_email")
    email_html = (f'<p><a class="btn btn-primary" href="mailto:{e(email)}">{e(email)}</a></p>'
                  if email else f'<p>{e(c["email_tbd"])}</p>')
    places = "".join(f"<li>{e(v)}</li>" for v in site["institutions"].values())
    body = page_head(None, c["title"], c["lead"]) + f"""
<section class="section">
  <div class="wrap cards cards-3">
    <div class="card"><h2>{e(c['email_title'])}</h2>{email_html}</div>
    <div class="card"><h2>{e(c['meetings_title'])}</h2><p>{e(c['meetings'])}</p></div>
    <div class="card"><h2>{e(c['where_title'])}</h2><ul class="plain">{places}</ul></div>
  </div>
</section>"""
    return frame(site, texts, lang, "contact", f"{c['title']} – {site['name']}", body)


BUILDERS = {"index": build_index, "research": build_research, "publications": build_publications,
            "talks": build_talks, "team": build_team, "contact": build_contact}


def build_root(site, texts):
    """Root page: sends the visitor to their browser's language, default otherwise."""
    langs = site["languages"]
    default = langs[0]
    robots = '<meta name="robots" content="noindex, nofollow">' if site.get("draft") else ""
    links = " · ".join(f'<a href="{l}/index.html" lang="{l}">{e(texts[l]["lang_name"])}</a>' for l in langs)
    return f"""<!doctype html>
<html lang="{default}">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
{robots}
<title>{e(site['name'])}</title>
<link rel="icon" href="assets/img/siesta-logo.png">
<script>
(function () {{
  var langs = {langs!r};
  var prefs = navigator.languages || [navigator.language || ""];
  for (var i = 0; i < prefs.length; i++) {{
    var code = (prefs[i] || "").slice(0, 2).toLowerCase();
    if (langs.indexOf(code) !== -1) {{ location.replace(code + "/index.html"); return; }}
  }}
  location.replace("{default}/index.html");
}})();
</script>
</head>
<body>
<p>{e(site['name'])}: {links}</p>
</body>
</html>
"""


def main():
    site = load("site.yml")
    langs = site["languages"]
    texts = {l: load(f"{l}.yml") for l in langs}
    for l in langs[1:]:
        fill_missing(texts[langs[0]], texts[l], "", l)
    check_ids(site, texts, langs[0])
    check_files(site)

    if OUT.exists():
        shutil.rmtree(OUT)
    OUT.mkdir()
    shutil.copytree(ASSETS, OUT / "assets")

    for lang in langs:
        (OUT / lang).mkdir()
        for page in PAGES:
            (OUT / lang / f"{page}.html").write_text(BUILDERS[page](site, texts, lang), encoding="utf-8")

    (OUT / "index.html").write_text(build_root(site, texts), encoding="utf-8")
    robots = "User-agent: *\nDisallow: /\n" if site.get("draft") else "User-agent: *\nAllow: /\n"
    (OUT / "robots.txt").write_text(robots, encoding="utf-8")
    (OUT / ".nojekyll").write_text("", encoding="utf-8")
    print(f"Built {len(langs) * len(PAGES) + 1} pages into {OUT}")

    if "--serve" in sys.argv:
        import functools
        import http.server
        handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
        print("Preview at http://localhost:8000  (Ctrl+C to stop)")
        http.server.ThreadingHTTPServer(("127.0.0.1", 8000), handler).serve_forever()


if __name__ == "__main__":
    main()
