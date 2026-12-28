#!/usr/bin/env python3
"""Build the Operators in Public site (GitHub Pages, static). Clean Lab Device look.

    python3 tools/build.py                       # builds into the repo root
    python3 tools/build.py --out DIR --preview   # builds a preview copy elsewhere
    python3 tools/build.py --content DIR         # use another content folder

Content:
  data/site.json                 base URL, socials, placeholders (email, analytics)
  data/benchmark.json            Day 0 baseline and weekly runs
  data/videos.json               posted videos, each linked to a day or plan
  content/days/*.json            one file per day (see content/README.md)
  content/skills/<slug>/SKILL.md the skill file a day points to
  plans/*.md                     the six earlier plans

Only "published" days are built. Empty URLs render nothing. Missing scores
show "pending". Nothing is invented. Pillow (optional) draws social cards.
"""
import glob, hashlib, html, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[1:]
def opt(name, default):
    return os.path.abspath(args[args.index(name) + 1]) if name in args else default
OUT = opt("--out", ROOT)
CONTENT = opt("--content", os.path.join(ROOT, "content"))
DATA = opt("--data", os.path.join(ROOT, "data"))
PREVIEW = "--preview" in args
e = html.escape

SITE = json.load(open(os.path.join(DATA, "site.json")))
BENCH = json.load(open(os.path.join(DATA, "benchmark.json")))
VIDEOS = json.load(open(os.path.join(DATA, "videos.json"))).get("videos", [])
BASE = SITE["baseUrl"].rstrip("/") + "/"
IX = "index.html" if PREVIEW else ""
SERIES = "Day X of training AI from successful businesses"
SUB = "One true story. One lesson. One free AI skill."
FOLLOW = "Watch an untrained AI learn business one true story at a time, and get each skill free."
DISCLOSE = ("Training here means giving an AI written skills (a playbook) and testing what it does in public, "
            "with a human checking the work. It is not model fine-tuning, it uses no company's private data, "
            "and featured businesses have not endorsed or reviewed our AI or skills.")

def _ver(f):
    return hashlib.md5(open(os.path.join(ROOT, "assets", f), "rb").read()).hexdigest()[:8]
CSSV, JSV, DEVV, JRNV = _ver("site.css"), _ver("site.js"), _ver("device.js"), _ver("journey.js")


# ---------- content ----------
def load_days():
    days = []
    for f in sorted(glob.glob(os.path.join(CONTENT, "days", "*.json"))):
        d = json.load(open(f))
        if d.get("status") != "published":
            continue
        for k in ("day", "business", "storyTitle", "lesson", "skillName", "skillSlug"):
            if d.get(k) in (None, ""):
                sys.exit(f"{os.path.basename(f)}: published day is missing '{k}'")
        days.append(d)
    days.sort(key=lambda d: d["day"])
    return days


def skill_md(d):
    p = d.get("skillMarkdownPath") or ""
    cands = [os.path.join(CONTENT, p), os.path.join(ROOT, p)] if p else []
    cands.append(os.path.join(CONTENT, "skills", d["skillSlug"], "SKILL.md"))
    for c in cands:
        if os.path.isfile(c):
            return open(c, encoding="utf-8").read()
    return None


def yt_id(url):
    m = re.search(r"(?:youtu\.be/|youtube\.com/(?:shorts/|watch\?v=|embed/))([A-Za-z0-9_-]{6,})", url or "")
    return m.group(1) if m else None


def videos_for(key):
    return [v for v in VIDEOS if v.get("skill") == key and v.get("url")]


# ---------- tiny markdown ----------
def inline(s):
    s = e(s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", s)
    return re.sub(r"`([^`]+)`", r"<code>\1</code>", s)


def md_html(text):
    out, mode = [], None
    def close():
        nonlocal mode
        if mode:
            out.append(f"</{mode}>"); mode = None
    for raw in (text or "").splitlines():
        l = raw.rstrip()
        if not l.strip():
            close(); continue
        m = re.match(r"^\s*(\d+)[.)]\s+(.*)", l)
        if m:
            if mode != "ol":
                close(); out.append("<ol>"); mode = "ol"
            out.append(f"<li>{inline(m.group(2))}</li>"); continue
        m = re.match(r"^\s*[-*]\s+(.*)", l)
        if m:
            if mode != "ul":
                close(); out.append("<ul>"); mode = "ul"
            out.append(f"<li>{inline(m.group(1))}</li>"); continue
        close()
        h = re.match(r"^#{1,4}\s+(.*)", l)
        out.append(f"<h3>{inline(h.group(1))}</h3>" if h else f"<p>{inline(l)}</p>")
    close()
    return "\n".join(out)


# ---------- page shell ----------
def ext(url):
    return f'href="{e(url)}" rel="noopener noreferrer" target="_blank"'


NAV = [("", "Home"), ("days/", "Skills"), ("videos/", "Videos"), ("guides/", "Guides"), ("scoreboard/", "Scoreboard"), ("about/", "Rules")]
TABS = [("", "Home"), ("days/", "Skills"), ("videos/", "Videos"), ("guides/", "Guides"), ("scoreboard/", "Scores")]


def L(root, p):
    return f"{root}{p}{IX}"


def section_of(path):
    for p, _ in sorted(NAV, key=lambda x: -len(x[0])):
        if p and path.startswith(p):
            return p
    if path.startswith("plans/"):
        return "days/"
    return "" if path == "" else None


def page(path, title, desc, body, og="assets/og.png", ld=None, extra_js=""):
    root = "../" * path.count("/")
    if path == "404.html":
        host_path = BASE.split("://", 1)[1]
        root = "/" + host_path.split("/", 1)[1] if "/" in host_path else "/"
    canon = BASE + path
    cur = section_of(path)
    def navlinks(items):
        return "".join(f'<a href="{L(root, p)}"{" aria-current=\"page\"" if cur == p else ""}>{n}</a>' for p, n in items)
    ldj = f'<script type="application/ld+json">{json.dumps(ld)}</script>\n' if ld else ""
    socials = []
    if SITE.get("instagram"):
        socials.append(f'<a {ext(SITE["instagram"])}>Instagram</a>')
    if SITE.get("youtube"):
        socials.append(f'<a {ext(SITE["youtube"])}>YouTube</a>')
    follow = f'<a class="follow-pill" {ext(SITE["instagram"])}>Follow</a>' if SITE.get("instagram") else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>{e(title)}</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(canon)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Operators in Public">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:url" content="{e(canon)}">
<meta property="og:image" content="{e(BASE + og)}">
<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{e(title)}">
<meta name="twitter:description" content="{e(desc)}">
<meta name="twitter:image" content="{e(BASE + og)}">
<meta name="theme-color" content="#F4F7FA">
<link rel="icon" href="{root}assets/favicon.png">
<link rel="icon" type="image/svg+xml" href="{root}assets/logo.svg">
<link rel="apple-touch-icon" href="{root}assets/apple-touch-icon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Space+Grotesk:wght@400..700&family=JetBrains+Mono:wght@400..700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}assets/site.css?v={CSSV}">
{ldj}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap bar">
<a class="brand" href="{L(root, '')}"><img src="{root}assets/logo.svg" alt="" width="34" height="34"><span>Operators in Public</span></a>
<nav class="topnav" aria-label="Main">{navlinks(NAV)}</nav>
{follow}
</div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap">
<p class="foot-brand"><img src="{root}assets/logo.svg" alt="" width="28" height="28">Operators in Public</p>
<nav aria-label="Footer">{navlinks(NAV)}{"".join(socials)}</nav>
<p>{e(FOLLOW)}</p>
<p class="fine"><strong>AI disclosure:</strong> {e(DISCLOSE)} Skills are general business ideas, not professional, financial or legal advice. Paid campaign clips are marked #ad.</p>
</div></footer>
<nav class="tabs" aria-label="Sections">{navlinks(TABS)}</nav>
<script src="{root}assets/site.js?v={JSV}" defer></script>
<script src="{root}assets/journey.js?v={JRNV}" defer></script>
{extra_js}</body>
</html>
"""


def kick(t, small=False):
    return f'<p class="kick{" small" if small else ""}"><span class="tick"></span>{e(t)}</p>'


def score_txt(v):
    return "pending" if v is None else str(v)


# ---------- shared pieces ----------
def day_card(d, root):
    r = d.get("receipt") or {}
    tags = " ".join(d.get("tags") or [])
    stat = f'<span class="cstat">{e(r["stat"])}</span>' if r.get("stat") else ""
    date = f'<span>{e(d["date"])}</span>' if d.get("date") else ""
    text = " ".join([d["business"], d["storyTitle"], d["lesson"], d["skillName"], tags]).lower()
    return (f'<a class="card" href="{L(root, "days/" + d["skillSlug"] + "/")}" '
            f'data-business="{e(d["business"].lower())}" data-category="{e((d.get("category") or "").lower())}" '
            f'data-type="{e((d.get("skillType") or "").lower())}" data-text="{e(text)} day {d["day"]}">'
            f'<span class="ckick">Day {d["day"]} · {e(d["business"])}</span>'
            f'<b class="ctitle">{e(d["storyTitle"])}</b>'
            f'<span class="clesson">{e(d["lesson"])}</span>{stat}'
            f'<span class="cmeta"><span>Skill: {e(d["skillName"])}</span>{date}</span></a>')


def video_card(v, root, link_skill=True):
    vid = yt_id(v["url"])
    thumb = f'<img src="https://i.ytimg.com/vi/{e(vid)}/hqdefault.jpg" alt="" loading="lazy">' if vid else ""
    plat = v.get("platform") or ("YouTube" if vid else "Video")
    skill = ""
    if link_skill and v.get("skill"):
        kind, _, key = v["skill"].partition(":")
        href = L(root, ("days/" if kind == "day" else "plans/") + key + "/")
        skill = f'<a class="chip" href="{href}">Get the skill →</a>'
    date = f'<span class="ckick">{e(v["date"])}</span>' if v.get("date") else ""
    return (f'<div class="card vcard"><a class="vthumb"{f" data-yt={chr(34)}{e(vid)}{chr(34)}" if vid else ""} {ext(v["url"])} aria-label="Watch {e(v["title"])} on {e(plat)}">{thumb}<span class="play"></span></a>'
            f'<div class="vbody"><span class="ckick">{e(plat)}</span><b>{e(v["title"])}</b>{date}<div class="vrow">{skill}<a class="chip" {ext(v["url"])}>Watch on {e(plat)}</a></div></div></div>')


def videos_block(key, root, own=None, own_title=None):
    vs = videos_for(key)
    # A day's own "videos" fields show here too, unless the same link is already listed in videos.json.
    listed = {v["url"] for v in vs}
    for plat, url in (own or {}).items():
        if url and url not in listed:
            vs.append({"title": own_title or "Video", "url": url, "platform": "YouTube" if plat == "youtube" else "Instagram"})
    if not vs:
        return ""
    return f'<section><h2 class="sh">Videos for this skill</h2><div class="grid">{"".join(video_card(v, root, False) for v in vs)}</div></section>'


def how_steps():
    steps = [("Story", "One true story from a successful business, with a receipt you can check."),
             ("Lesson", "The move behind it, said in plain words."),
             ("Skill added", "The lesson becomes a written skill, added to the same AI. It keeps every skill from earlier days."),
             ("Benchmark", "Each week the AI runs the same business tasks as on Day 0, scored the same way, drops included.")]
    return '<ol class="flow">' + "".join(
        f'<li><span class="n">0{i + 1}</span><span class="fl">{e(t)}</span><p>{e(x)}</p></li>' for i, (t, x) in enumerate(steps)) + "</ol>"


def email_block():
    # PLACEHOLDER: no email provider chosen yet (data/site.json "emailProvider": null).
    # The form is disabled and submits nowhere. Wire it up only once a provider exists.
    return """<section class="band"><div class="wrap narrow">
<div class="panel">
<p class="kick"><span class="tick"></span>Email list</p>
<h2>The email list isn't open yet.</h2>
<p class="muted">Until it opens, follow on Instagram or YouTube for each new day.</p>
<form class="eform" aria-label="Email sign-up, not open yet" onsubmit="return false">
<label for="email" class="vh">Email</label>
<input id="email" type="email" placeholder="you@example.com" disabled>
<button type="button" disabled>Not open yet</button>
</form>
</div></div></section>"""


def latest_bench():
    w = BENCH.get("weeks") or []
    return w[-1] if w else None


# ---------- pages ----------
def home(days, plans_list):
    root = ""
    cur = days[-1] if days else None
    n = len(days)
    d0 = (BENCH.get("day0") or {}).get("score")
    lb = latest_bench()
    if d0 is None:
        bench, bench_short = "Pending: Day 0 test not run yet", "Day 0 test: pending"
    elif lb and lb.get("score") is not None:
        bench = bench_short = f'{lb["score"]} now vs {d0} on Day 0'
    else:
        bench = bench_short = f"Day 0 baseline: {d0}"
    if cur:
        curtxt = f'Day {cur["day"]}'
        latest = f'<a href="{L(root, "days/" + cur["skillSlug"] + "/")}">{e(cur["skillName"])}</a>'
    else:
        curtxt, latest = "Day 1 starts soon", "None yet"
    # screens for the 3D device: real site data only
    clip = next((v for v in reversed(VIDEOS) if v.get("file")), None)
    screens = [
        {"k": "Operators in Public", "t": "Training AI from successful businesses.", "s": SUB, "href": L(root, "days/"), "go": "Open the skills"},
        {"k": "The idea", "t": "One true story a day.", "s": "Each story becomes one written skill for the same AI, and the skill is yours free.", "href": L(root, "guides/"), "go": "How skills work"},
        {"k": "Skill stack", "t": f"{n} skill{'' if n == 1 else 's'}", "s": "The AI starts with none and gains one each delivered day." if n == 0 else f"Latest: {cur['skillName']}", "bars": n, "href": L(root, "days/"), "go": "See the stack"},
        {"k": "Benchmark", "t": bench_short, "s": "Same tasks every week, scored the same way, drops included.", "href": L(root, "scoreboard/"), "go": "Open the scoreboard"},
    ]
    if clip:
        screens.append({"k": "Now playing", "t": clip["title"], "s": "", "video": clip["file"], "href": clip["url"], "go": "Watch it"})
    elif VIDEOS:
        v = VIDEOS[-1]
        screens.append({"k": "Latest video", "t": v["title"], "s": "Tap to watch.", "href": L(root, "videos/"), "go": "Open the videos"})
    else:
        screens.append({"k": "Free now", "t": f"{len(plans_list)} free plans", "s": "Five-step plans from our first clips, ready to use today.", "href": L(root, "plans/"), "go": "Open the plans"})
    scr_list = "".join(f"<li>{e(s['k'])}: {e(s['t'])}. {e(s.get('s', ''))}</li>" for s in screens)
    grid = ("\n".join(day_card(d, root) for d in reversed(days[-6:])) if days else
            '<div class="empty"><p>No days are published yet. Day 1 goes up here once its story, skill and proof are all ready the same day.</p></div>')
    vids = "".join(video_card(v, root) for v in list(reversed(VIDEOS))[:3])
    vband = f"""<section class="band"><div class="wrap">
<div class="head"><div>{kick("Videos")}<h2>Watch, then grab the skill.</h2></div><a class="btn ghost" href="{L(root, "videos/")}">All videos</a></div>
<div class="grid">{vids}</div></div></section>""" if VIDEOS else ""
    ig = f'<a class="btn ghost" {ext(SITE["instagram"])}>Follow on Instagram</a>' if SITE.get("instagram") else ""
    body = f"""<section class="hero"><div class="wrap split">
<div>
{kick("Operators in Public")}
<h1>Training AI from <em>successful businesses</em>.</h1>
<p class="lede">{e(SUB)}</p>
<p class="follow">{e(FOLLOW)}</p>
<div class="cta"><a class="btn" href="{L(root, "days/")}">Open the skills</a>{ig}</div>
</div>
<div>
<div class="stage" id="device" data-screens="{e(json.dumps(screens))}">
<div class="fallback" aria-hidden="true"><div class="phone"><span>{e(screens[0]["k"])}</span><b>{e(screens[0]["t"])}</b></div></div>
</div>
<div class="devbar"><a class="now" id="devNow" href="{e(screens[0]["href"])}">{e(screens[0]["go"])} →</a><div class="ctl"><button type="button" id="devPrev" aria-label="Previous screen">‹</button><button type="button" id="devNext" aria-label="Next screen">›</button></div></div>
<ul class="vh">{scr_list}</ul>
</div>
</div></section>
<section class="band tight"><div class="wrap">
<dl class="stats">
<div><dt>Current day</dt><dd>{e(curtxt)}</dd></div>
<div><dt>Latest skill</dt><dd>{latest}</dd></div>
<div><dt>Skill stack</dt><dd>{n} skill{"" if n == 1 else "s"}</dd></div>
<div><dt>Benchmark vs Day 0</dt><dd>{e(bench)}</dd></div>
</dl>
</div></section>
<section class="band"><div class="wrap">
<div class="head"><div>{kick("Latest days")}<h2>New skills, newest first.</h2></div><a class="btn ghost" href="{L(root, "days/")}">Skill library</a></div>
<div class="grid">{grid}</div>
</div></section>
{vband}
<section class="band"><div class="wrap">
{kick("How it works")}
<h2>One AI. One skill a day. Same tests every week.</h2>
{how_steps()}
</div></section>
<section class="band"><div class="wrap">
<div class="head"><div>{kick("Guides")}<h2>New to AI skills? Start here.</h2></div><a class="btn ghost" href="{L(root, "guides/")}">All guides</a></div>
<div class="grid">{"".join(guide_card(g, root) for g in GUIDES)}</div>
</div></section>
<section class="band"><div class="wrap narrow">
<div class="panel">
{kick("Honesty note")}
<p>{e(DISCLOSE)}</p>
<p class="muted">Day numbers count delivered days only. A missed or failed day pauses the count, and no score is shown before its test runs. <a href="{L(root, "about/")}">Read the rules</a>.</p>
</div></div></section>
{email_block()}"""
    js = f'<script src="assets/device.js?v={DEVV}" defer></script>\n'
    return page("", "Operators in Public: Day X of training AI from successful businesses",
                f"{SUB} {FOLLOW}", body,
                ld={"@context": "https://schema.org", "@type": "WebSite", "name": "Operators in Public", "url": BASE},
                extra_js=js)


def library(days, plans_list):
    root = "../"
    def sel(i, label, vals):
        if len(vals) < 2:
            return ""
        o = "".join(f'<option value="{e(v.lower())}">{e(v)}</option>' for v in vals)
        return f'<label class="f"><span>{label}</span><select id="{i}"><option value="">All</option>{o}</select></label>'
    cats = sorted({d["category"] for d in days if d.get("category")})
    types = sorted({d["skillType"] for d in days if d.get("skillType")})
    biz = sorted({d["business"] for d in days})
    filt = (f"""<div class="filters" id="filters" hidden>
<label class="f grow"><span>Search</span><input id="q" type="search" placeholder="Business, lesson, skill or day"></label>
{sel("fb", "Business", biz)}{sel("fc", "Category", cats)}{sel("ft", "Skill type", types)}
</div><p class="muted" id="count" aria-live="polite"></p>""" if days else "")
    grid = (f'<div class="grid" id="lib">{"".join(day_card(d, root) for d in days)}</div>' if days else
            '<div class="empty"><p>No days are published yet. Each day\'s skill appears here with its story, receipt, video and SKILL.md once that day is fully delivered.</p></div>')
    pcards = "".join(plan_card(p, root) for p in plans_list)
    body = f"""<section class="hero small"><div class="wrap">
{kick("Skill library")}
<h1>Every day, every skill.</h1>
<p class="lede">Each day is one business story, the lesson in it, and the AI skill built from it.</p>
<p class="follow">New to skills? <a href="{L(root, "guides/use-a-skill/")}">Here's how to use one</a>.</p>
</div></section>
<section class="band tight"><div class="wrap">{filt}{grid}</div></section>
<section class="band"><div class="wrap">
<div class="head"><div>{kick("Earlier plans")}<h2>Free plans from our first clips.</h2></div></div>
<p class="sub">Before the daily series, six clips became five-step plans. They aren't part of the Day count.</p>
<div class="grid">{pcards}</div>
</div></section>"""
    return page("days/", "Skill library · Operators in Public",
                "Every published day: the business story, the lesson and the free AI skill built from it.", body)


def day_page(d, i, days):
    root = "../../"
    r = d.get("receipt") or {}
    bm = d.get("benchmark") or {}
    md = skill_md(d)
    rec = []
    if r.get("stat"):
        rec.append(f'<p class="big">{e(r["stat"])}</p>')
    if r.get("sourceName"):
        src = f'<a {ext(r["sourceUrl"])}>{e(r["sourceName"])}</a>' if r.get("sourceUrl") else e(r["sourceName"])
        rec.append(f'<p class="muted">Source: {src}</p>')
    if r.get("image"):
        rec.append(f'<img src="{e(r["image"])}" alt="{e(r.get("imageAlt") or "Receipt")}" loading="lazy">')
    sheet = md_html(d.get("humanSheet") or "")
    if md:
        skill = f"""<div class="panel skillmd">
<div class="phead"><span>SKILL.md</span><span class="pact"><button type="button" class="copy" data-copy="skillmd" hidden>Copy</button><a class="dl" href="SKILL.md" download="{e(d["skillSlug"])}-SKILL.md">Download</a></span></div>
<pre id="skillmd" tabindex="0"><code>{e(md)}</code></pre>
<p class="fine">How to use it: <a href="{L(root, "guides/use-a-skill/")}">add a skill to your AI</a>.</p></div>"""
    else:
        skill = '<div class="panel"><p class="muted">This day\'s SKILL.md isn\'t posted yet.</p></div>'
    def row(k, v):
        return f'<tr><th scope="row">{e(k)}</th><td>{v}</td></tr>'
    bmt = ""
    if bm:
        bmt = '<div class="scroll"><table class="bm">' + "".join([
            row("Task", e(bm.get("task") or "Not set")),
            row("Before (untrained)", f'<pre>{e(bm["beforeOutput"])}</pre>' if bm.get("beforeOutput") else "Benchmark pending"),
            row("After (skill added)", f'<pre>{e(bm["afterOutput"])}</pre>' if bm.get("afterOutput") else "Benchmark pending"),
            row("Score, before → after", f'{score_txt(bm.get("beforeScore"))} → {score_txt(bm.get("afterScore"))}'),
            row("Attempts", e(str(bm["attempts"])) if bm.get("attempts") else "Not recorded yet"),
            row("Model and setup", e(" · ".join(x for x in (bm.get("model"), bm.get("setup")) if x)) or "Not disclosed yet"),
            row("Human check", e(bm.get("humanCorrection") or "Not recorded yet"))]) + "</table></div>"
    stack = "".join(f'<li{" class=\"on\"" if x is d else ""}><a href="{L(root, "days/" + x["skillSlug"] + "/")}"><span>Day {x["day"]}</span>{e(x["skillName"])}</a></li>' for x in days)
    v = d.get("videos") or {}
    vids = "".join(([f'<a class="btn ghost" {ext(v["youtube"])}>Watch on YouTube</a>'] if v.get("youtube") else []) +
                   ([f'<a class="btn ghost" {ext(v["instagram"])}>Watch on Instagram</a>'] if v.get("instagram") else []))
    prev = days[i - 1] if i else None
    nxt = days[i + 1] if i + 1 < len(days) else None
    pn = '<nav class="pn" aria-label="Other days">'
    pn += f'<a href="{L(root, "days/" + prev["skillSlug"] + "/")}"><span>Day {prev["day"]}</span>{e(prev["skillName"])}</a>' if prev else "<span></span>"
    pn += f'<a class="r" href="{L(root, "days/" + nxt["skillSlug"] + "/")}"><span>Day {nxt["day"]}</span>{e(nxt["skillName"])}</a>' if nxt else "<span></span>"
    pn += "</nav>"
    body = f"""<article class="wrap narrow dayp">
<a class="back" href="{L(root, "days/")}">← Skill library</a>
{kick(f"Day {d['day']} · {d['business']}")}
<h1>{e(d["storyTitle"])}</h1>
<p class="lede"><strong>The lesson:</strong> {e(d["lesson"])}</p>
{f'<div class="cta">{vids}</div>' if vids else ""}
<section><h2 class="sh">Receipt</h2><div class="panel receipt">{"".join(rec) or '<p class="muted">Receipt not posted yet.</p>'}</div></section>
<section><h2 class="sh">The skill: {e(d["skillName"])}</h2>
<div class="panel sheet">{kick("Plain-English version", True)}{sheet or '<p class="muted">Not posted yet.</p>'}</div>
{skill}</section>
{videos_block("day:" + d["skillSlug"], root, d.get("videos"), d["skillName"])}
<section><h2 class="sh">Benchmark, before and after</h2>{bmt or '<p class="muted">Benchmark pending.</p>'}
<p class="fine">AI output is shown as it came out. Attempts are counted above, and any human correction is listed.</p></section>
<section><h2 class="sh">Skill stack</h2><p class="muted">Skill {i + 1} of {len(days)} in the AI's stack. The AI keeps every earlier skill.</p><ol class="stack">{stack}</ol></section>
{pn}
</article>"""
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": d["storyTitle"],
          "about": d["business"], "url": BASE + f"days/{d['skillSlug']}/"}
    if d.get("date"):
        ld["datePublished"] = d["date"]
    return page(f"days/{d['skillSlug']}/", f"Day {d['day']}: {d['skillName']} · Operators in Public",
                f"Day {d['day']}, {d['business']}: {d['lesson']} Free AI skill: {d['skillName']}.",
                body, og=f"days/{d['skillSlug']}/og.png", ld=ld), md


def videos_page():
    root = "../"
    if VIDEOS:
        grid = f'<div class="grid">{"".join(video_card(v, root) for v in reversed(VIDEOS))}</div>'
    else:
        grid = '<div class="empty"><p>No videos are listed here yet. Each video goes up with a link to the skill it teaches, so you can watch and then use it.</p></div>'
    yt = f' <a {ext(SITE["youtube"])}>YouTube</a>' if SITE.get("youtube") else ""
    body = f"""<section class="hero small"><div class="wrap">
{kick("Video library")}
<h1>Watch the story. Get the skill.</h1>
<p class="lede">Every video here links to the free skill it teaches.</p>
<p class="follow">Everything we post is also on{yt}{" and" if yt and SITE.get("instagram") else ""}{f' <a {ext(SITE["instagram"])}>Instagram</a>' if SITE.get("instagram") else ""}.</p>
</div></section>
<section class="band tight"><div class="wrap">{grid}</div></section>"""
    return page("videos/", "Video library · Operators in Public",
                "Every Operators in Public video, each linked to the free AI skill it teaches.", body)


# ---------- guides ----------
GUIDES = [
    {"slug": "use-a-skill", "title": "How to use a skill with your AI", "time": "5 min",
     "blurb": "What a SKILL.md file is, and how to give one to Claude, ChatGPT or any AI chat.",
     "body": [
        ("What a skill is", ["A skill is a short written playbook for an AI. It lives in a plain text file called SKILL.md.",
                             "It tells the AI when to use the skill, the steps to follow, what to ask you for, and when to stop and check with you. It doesn't change the AI itself. It's instructions, like handing a new hire a checklist."]),
        ("Get the file", ["1. Open the skill's page in the Skill library.",
                          "2. Tap **Download** to save SKILL.md, or **Copy** to copy its text.",
                          "3. Read it once yourself. You should know what you're asking the AI to do."]),
        ("Give it to your AI", ["- **Claude:** add it as a skill, or paste it into a project's instructions so every chat in that project uses it.",
                                "- **ChatGPT:** paste it into a custom GPT's instructions, or at the top of a new chat.",
                                "- **Any other AI chat:** paste the text at the start of the chat and add: \"Follow this skill for this conversation.\"",
                                "Menus change often, so if a step looks different, look for where that app keeps instructions or projects."]),
        ("Use it", ["1. Ask for the job the skill covers, in plain words.",
                    "2. Answer what it asks for with your real details. Leave out passwords, card numbers and anything private you wouldn't put in an email.",
                    "3. Treat what comes back as a draft. Check numbers, names, prices and anything that goes to a customer before you use it."]),
        ("When it goes wrong", ["- If the answer misses, say what's wrong and ask it to follow the skill's steps again.",
                                "- If it keeps missing, the skill may not fit your business. That's fine. Keep the parts that help.",
                                "- An AI can be confidently wrong. You stay the one who decides."]),
     ]},
    {"slug": "run-a-skill", "title": "How to run a skill on a real task", "time": "15 min",
     "blurb": "Test a skill on one real job, the same way we test ours: before and after, with a human check.",
     "body": [
        ("Pick one real task", ["Choose one job from this week that the skill is meant for, like a pricing page, a hard email or a cash plan. Small and real beats big and made up."]),
        ("Decide what good looks like first", ["Write two or three lines before you run anything. For example: \"Names a price, gives one reason, under 120 words.\" This keeps you honest when you judge the result."]),
        ("Run it twice", ["1. **Before:** ask your AI to do the task with no skill. Save the answer.",
                          "2. **After:** add the skill and ask again with the same words. Save that answer too.",
                          "3. Count your tries. If it took three attempts, write down three."]),
        ("Check it like a person would", ["- Is every fact true, and every number one you'd stand behind?",
                                          "- Would you send it as it is? If not, what did you change?",
                                          "- Did the skill stop and ask you where it should?"]),
        ("Keep a short record", ["Write the task, the before and after, your score out of 10, the number of tries and what you fixed. After a few runs you'll know whether the skill earns a place in your stack."]),
     ]},
    {"slug": "operate-with-skills", "title": "How to operate with a skill stack", "time": "10 min",
     "blurb": "Keep your skills organized, test them on a schedule, and stay in charge of what the AI does.",
     "body": [
        ("One skill per job", ["Keep each skill focused on one job. \"Write the hard email\" is a skill. \"Run my business\" isn't."]),
        ("Keep them in one place", ["- One folder for your skills, with a clear name and the date you added each one.",
                                    "- Note where each skill came from and what you changed.",
                                    "- When you change a skill, save it as a new version so you can go back."]),
        ("Test on a schedule", ["Once a week, run the same few tasks with your current skills and score them the same way. If a score drops after you add or change a skill, you'll see which one caused it. That's how our weekly benchmark works."]),
        ("Stay in charge", ["- Your AI drafts. You approve anything that sends, pays, signs or deletes.",
                            "- Keep private customer data, passwords and bank details out of chats.",
                            "- Retire skills that don't help. A short stack you trust beats a long one you don't."]),
        ("Grow it one day at a time", ["Add one skill, use it on real work, keep it only if it helps. That's the whole Operators in Public method, and it works for a team of one."]),
     ]},
]


def guide_card(g, root):
    return (f'<a class="card" href="{L(root, "guides/" + g["slug"] + "/")}"><span class="ckick">Guide · {e(g["time"])}</span>'
            f'<b class="ctitle">{e(g["title"])}</b><span class="clesson">{e(g["blurb"])}</span>'
            f'<span class="cmeta"><span>Read the guide</span><span>→</span></span></a>')


def guides_pages():
    root = "../"
    body = f"""<section class="hero small"><div class="wrap">
{kick("Guides")}
<h1>How to use, run and keep AI skills.</h1>
<p class="lede">Plain guides for getting value from every free skill on this site, with any AI you already use.</p>
</div></section>
<section class="band tight"><div class="wrap"><div class="grid">{"".join(guide_card(g, root) for g in GUIDES)}</div></div></section>"""
    out = [("guides/", page("guides/", "Guides · Operators in Public",
                            "How to use, run and operate with AI skills, in plain English.", body))]
    root2 = "../../"
    for i, g in enumerate(GUIDES):
        secs = "".join(f"<h2>{e(h)}</h2>{md_html(chr(10).join(lines))}" for h, lines in g["body"])
        prev = GUIDES[i - 1] if i else None
        nxt = GUIDES[i + 1] if i + 1 < len(GUIDES) else None
        pn = '<nav class="pn" aria-label="Other guides">'
        pn += f'<a href="{L(root2, "guides/" + prev["slug"] + "/")}"><span>Previous</span>{e(prev["title"])}</a>' if prev else "<span></span>"
        pn += f'<a class="r" href="{L(root2, "guides/" + nxt["slug"] + "/")}"><span>Next</span>{e(nxt["title"])}</a>' if nxt else "<span></span>"
        pn += "</nav>"
        art = f"""<article class="wrap narrow dayp guide">
<a class="back" href="{L(root2, "guides/")}">← Guides</a>
{kick("Guide · " + g["time"])}
<h1>{e(g["title"])}</h1>
<p class="lede">{e(g["blurb"])}</p>
{secs}
<div class="note"><strong>Ready to try one?</strong> <a href="{L(root2, "days/")}">Open the skill library</a>.</div>
{pn}
</article>"""
        out.append((f"guides/{g['slug']}/", page(f"guides/{g['slug']}/", f"{g['title']} · Operators in Public", g["blurb"], art)))
    return out


def scoreboard(days):
    d0 = BENCH.get("day0") or {}
    weeks = BENCH.get("weeks") or []
    tasks = BENCH.get("tasks") or []
    if d0.get("score") is not None:
        runs = [{"label": "Day 0", "score": d0["score"]}] + weeks
        top = max([w.get("score") or 0 for w in runs] + [1])
        rows = "".join(f'<li><span class="wk">{e(w["label"])}</span><span class="barw"><span class="fill" style="width:{(w.get("score") or 0) / top * 100:.1f}%"></span></span><span class="sc">{score_txt(w.get("score"))}{" ↓" if w.get("regression") else ""}</span></li>' for w in runs)
        chart = f'<ol class="bars panel">{rows}</ol>'
    else:
        chart = '<div class="empty"><p>No benchmark has run yet. The Day 0 baseline runs before Day 1, and its tasks, rubric and setup go up here before any score is shown.</p></div>'
    tl = "".join(f"<li>{e(t)}</li>" for t in tasks)
    stack = "".join(f'<li><a href="{L("../", "days/" + x["skillSlug"] + "/")}"><span>Day {x["day"]}</span>{e(x["skillName"])}</a></li>' for x in days)
    body = f"""<section class="hero small"><div class="wrap">
{kick("Scoreboard")}
<h1>Same tests. Every week.</h1>
<p class="lede">The AI runs the same business tasks as on Day 0, with the same prompts and the same scoring. Drops are shown too.</p>
</div></section>
<section class="band tight"><div class="wrap narrow">
{chart}
<div class="two" style="margin-top:14px">
<div class="panel"><h2 class="sh">Benchmark tasks</h2>{f"<ol>{tl}</ol>" if tl else '<p class="muted">Posted with the Day 0 baseline.</p>'}</div>
<div class="panel"><h2 class="sh">Rubric, model and setup</h2>
<p><strong>Rubric:</strong> {e(BENCH.get("rubric") or "Posted with the Day 0 baseline.")}</p>
<p><strong>Model:</strong> {e(BENCH.get("model") or "Disclosed with the Day 0 baseline.")}</p>
<p><strong>Setup:</strong> {e(BENCH.get("setup") or "Disclosed with the Day 0 baseline.")}</p>
<p class="fine">Any change to tasks, rubric, model or setup is announced and re-baselined, never swapped in quietly.</p></div>
</div>
<div class="panel"><h2 class="sh">Current skill stack</h2>{f'<ol class="stack">{stack}</ol>' if stack else '<p class="muted">Empty. The AI starts with no skills.</p>'}</div>
<p class="fine">AI disclosure: the scores are from an AI running written skills, checked by a person.</p>
</div></section>"""
    return page("scoreboard/", "Scoreboard · Operators in Public",
                "Weekly benchmark of the AI against its Day 0 baseline, with the full skill stack.", body)


def about():
    rules = [
        ("What training means", DISCLOSE),
        ("One AI, growing", "We start with one untrained AI: no skills and no business instructions beyond a base setup we disclose. Each delivered day adds exactly one skill, and the AI keeps every earlier one."),
        ("Same tests", "Before Day 1 the AI runs a fixed set of real business tasks. Every week it runs the same tasks, prompts and rubric again, and we post the score next to Day 0, drops included."),
        ("Retries disclosed", "We show the first run or say how many attempts it took. The model and setup are always listed."),
        ("Skills are really added", "A skill counts only once it's added to the AI and shown working. A skill that doesn't work as described doesn't post."),
        ("Day numbers are earned", "The count goes up only when a day's story, skill and proof are all delivered. A missed or failed day pauses it. No fake numbers and no quiet resets."),
        ("Real receipts", "Every claim traces to a named source. Receipt screenshots appear only when we have the rights to show them."),
        ("AI disclosure", "AI helps research, write and test the content and the skills. A person reviews each post before it goes up."),
        ("Corrections", "If we get something wrong, we fix the page and say what changed."),
    ]
    items = "".join(f'<div class="panel"><h2 class="sh">{e(t)}</h2><p>{e(x)}</p></div>' for t, x in rules)
    body = f"""<section class="hero small"><div class="wrap">
{kick("About and rules")}
<h1>Show what real entrepreneurs are actually doing.</h1>
<p class="lede">Operators in Public shows real business moves in public so other builders can copy them, and turns each one into an AI skill anyone can use.</p>
</div></section>
<section class="band tight"><div class="wrap narrow rules">{items}</div></section>"""
    return page("about/", "About and rules · Operators in Public",
                "Our mission, what training AI means here, and the honesty rules we run by.", body)


# ---------- earlier plans ----------
PLAN_ORDER = ["rule", "price", "undo", "circle", "timing", "fear"]
PLAN_TIME = {"rule": "About 30 min", "price": "About 1 hour", "undo": "About 45 min",
             "circle": "About 45 min", "timing": "About 45 min", "fear": "About 1 hour"}


def parse_plan(path):
    raw = open(path, encoding="utf-8").read().splitlines()
    word = raw[0].split(":", 1)[1].strip()
    i = next(k for k, l in enumerate(raw) if l.strip().startswith("THE ") and l.strip() == l.strip().upper())
    title = raw[i].strip().title().replace("'S", "'s")
    blocks, cur, foot = [], None, ""
    for l in raw[i + 2:]:
        s = l.strip()
        if not s or s.startswith("Follow @operatorsinpublic"):
            continue
        if s.startswith("Based on"):
            foot = s; continue
        if re.match(r"^Step \d\.", s) or s == "How you'll know it's working":
            cur = {"h": s, "lines": []}; blocks.append(cur); continue
        if cur is None:
            cur = {"h": None, "lines": []}; blocks.append(cur)
        cur["lines"].append(s)
    return {"id": os.path.basename(path)[:-3], "word": word, "title": title,
            "promise": raw[i + 1].strip(), "blocks": blocks, "foot": foot}


def plan_md(p):
    out = [f"# {p['title']}", "", p["promise"], ""]
    for b in p["blocks"]:
        if b["h"]:
            out += [f"## {b['h']}", ""]
        out += b["lines"] + [""]
    return "\n".join(out + ["---", "", p["foot"], ""])


def plan_card(p, root):
    return (f'<a class="card" href="{L(root, "plans/" + p["id"] + "/")}"><span class="ckick">Plan · {e(p["word"])}</span>'
            f'<b class="ctitle">{e(p["title"])}</b><span class="clesson">{e(p["promise"])}</span>'
            f'<span class="cmeta"><span>5 steps · {PLAN_TIME[p["id"]]}</span></span></a>')


def plans_pages(ps):
    body = f"""<section class="hero small"><div class="wrap">
{kick("Earlier plans")}
<h1>Six free plans from our first clips.</h1>
<p class="lede">Each takes one move from a real operator and turns it into five steps. They came before the daily series and aren't part of the Day count.</p>
</div></section>
<section class="band tight"><div class="wrap"><div class="grid">{"".join(plan_card(p, "../") for p in ps)}</div></div></section>"""
    out = [("plans/", page("plans/", "Earlier plans · Operators in Public",
                           "Six free five-step business plans from the first Operators in Public clips.", body))]
    root = "../../"
    for i, p in enumerate(ps):
        h, n = "", 0
        for b in p["blocks"]:
            inner = md_html("\n".join(b["lines"]))
            if not b["h"]:
                h += f'<div class="panel story">{kick("The story", True)}{inner}</div>'
            elif b["h"].startswith("Step"):
                n += 1
                h += f'<section class="step"><span class="snum">{n:02d}</span><div><h3>{e(re.sub(r"^Step \d\.\s*", "", b["h"]))}</h3>{inner}</div></section>'
            else:
                h += f'<div class="panel measure"><h3>{e(b["h"])}</h3>{inner}</div>'
        prev = ps[i - 1] if i else None
        nxt = ps[i + 1] if i + 1 < len(ps) else None
        pn = '<nav class="pn" aria-label="Other plans">'
        pn += f'<a href="{L(root, "plans/" + prev["id"] + "/")}"><span>Previous</span>{e(prev["word"])}</a>' if prev else "<span></span>"
        pn += f'<a class="r" href="{L(root, "plans/" + nxt["id"] + "/")}"><span>Next</span>{e(nxt["word"])}</a>' if nxt else "<span></span>"
        pn += "</nav>"
        art = f"""<article class="wrap narrow dayp">
<a class="back" href="{L(root, "plans/")}">← Earlier plans</a>
{kick("Plan · " + p["word"])}
<h1>{e(p["title"])}</h1>
<p class="lede">{e(p["promise"])}</p>
<p class="meta">5 steps · {PLAN_TIME[p["id"]]} · <a href="{p["id"]}.md" download>Download as Markdown</a></p>
{h}
{videos_block("plan:" + p["id"], root)}
<p class="fine">{e(p["foot"])}</p>
{pn}
</article>"""
        out.append((f"plans/{p['id']}/", page(f"plans/{p['id']}/", f"{p['title']} · Operators in Public", p["promise"], art)))
        out.append((f"plans/{p['id']}/{p['id']}.md", plan_md(p)))
    return out


# ---------- social cards (1200x630) ----------
def card_png(path, top, title, line2, line3):
    try:
        from PIL import Image, ImageDraw, ImageFont
    except ImportError:
        return False
    fonts = {"b": ["/usr/share/fonts/opentype/inter/Inter-Bold.otf", "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"],
             "r": ["/usr/share/fonts/opentype/inter/Inter-Regular.otf", "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"],
             "m": ["/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf", "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"]}
    def F(k, size):
        for f in fonts[k]:
            if os.path.isfile(f):
                return ImageFont.truetype(f, size)
        return ImageFont.load_default()
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), (244, 247, 250))
    d = ImageDraw.Draw(im, "RGBA")
    for x in range(0, W, 28):
        d.line((x, 0, x, H), fill=(7, 176, 173, 18))
    for y in range(0, H, 28):
        d.line((0, y, W, y), fill=(7, 176, 173, 18))
    d.rounded_rectangle((48, 48, W - 48, H - 48), 28, fill=(255, 255, 255, 235), outline=(217, 226, 234, 255), width=2)
    logo = os.path.join(ROOT, "assets", "logo.png")
    if os.path.isfile(logo):
        lg = Image.open(logo).convert("RGBA").resize((72, 72))
        im.paste(lg, (W - 96 - 72, 84), lg)
    d.rounded_rectangle((96, 108, 136, 113), 2, fill=(7, 176, 173))
    d.text((152, 96), top.upper(), font=F("m", 26), fill=(10, 127, 125))
    def wrap(t, f, w):
        out, cur = [], ""
        for word in t.split():
            nxt = (cur + " " + word).strip()
            if d.textlength(nxt, font=f) > w and cur:
                out.append(cur); cur = word
            else:
                cur = nxt
        return out + ([cur] if cur else [])
    y, tf, lf = 170, F("b", 56), F("r", 30)
    for ln in wrap(title, tf, W - 220)[:3]:
        d.text((96, y), ln, font=tf, fill=(14, 26, 36)); y += 66
    y += 14
    for ln in wrap(line2, lf, W - 220)[:2]:
        d.text((96, y), ln, font=lf, fill=(90, 107, 120)); y += 40
    d.text((96, H - 120), line3, font=F("m", 28), fill=(19, 34, 63))
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, optimize=True)
    return True


# ---------- write ----------
def write(rel, text):
    p = os.path.join(OUT, rel)
    if rel.endswith("/") or rel == "":
        p = os.path.join(p, "index.html")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write(text)


def main():
    days = load_days()
    plans_list = [parse_plan(os.path.join(ROOT, "plans", f"{k}.md")) for k in PLAN_ORDER]
    for d in ("days", "scoreboard", "about", "skills", "videos", "guides"):
        shutil.rmtree(os.path.join(OUT, d), ignore_errors=True)
    for f in glob.glob(os.path.join(OUT, "plans", "*", "")):
        shutil.rmtree(f, ignore_errors=True)
    if OUT != ROOT:
        shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"), dirs_exist_ok=True)
        if os.path.isdir(os.path.join(ROOT, "media")):
            shutil.copytree(os.path.join(ROOT, "media"), os.path.join(OUT, "media"), dirs_exist_ok=True)
    write("", home(days, plans_list))
    write("days/", library(days, plans_list))
    urls = ["", "days/", "videos/", "guides/", "scoreboard/", "about/", "plans/"]
    for i, d in enumerate(days):
        html_s, md = day_page(d, i, days)
        write(f"days/{d['skillSlug']}/", html_s)
        if md:
            write(f"days/{d['skillSlug']}/SKILL.md", md)
        card_png(os.path.join(OUT, "days", d["skillSlug"], "og.png"), f"Day {d['day']} · {d['business']}",
                 d["lesson"], f"Skill: {d['skillName']}", "Operators in Public")
        urls.append(f"days/{d['skillSlug']}/")
    write("videos/", videos_page())
    for rel, text in guides_pages():
        write(rel, text)
        if rel != "guides/":
            urls.append(rel)
    write("scoreboard/", scoreboard(days))
    write("about/", about())
    for rel, text in plans_pages(plans_list):
        write(rel, text)
        if rel.endswith("/") and rel != "plans/":
            urls.append(rel)
    card_png(os.path.join(OUT, "assets", "og.png"), "Operators in Public", "Training AI from successful businesses.", SUB, "One free AI skill a day")
    write("404.html", page("404.html", "Not found · Operators in Public", "Page not found.",
          f'<section class="hero small"><div class="wrap">{kick("404")}<h1>That page isn\'t here.</h1>'
          f'<div class="cta"><a class="btn" href="{e(BASE)}">Back home</a></div></div></section>'))
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"<url><loc>{e(BASE + u)}</loc></url>\n" for u in urls) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n")
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    print(f"built: {len(days)} day(s), {len(VIDEOS)} video(s), {len(GUIDES)} guides, 6 plans -> {OUT}")


main()
