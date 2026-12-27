#!/usr/bin/env python3
"""Build the Operators in Public site (GitHub Pages, static).

    python3 tools/build.py                       # builds into the repo root
    python3 tools/build.py --out DIR --preview   # builds a preview copy elsewhere

Content:
  data/site.json                 site settings (base URL, socials, placeholders)
  data/benchmark.json            Day 0 baseline + weekly benchmark runs
  content/days/*.json            one file per day (see content/README.md)
  content/skills/<slug>/SKILL.md the skill file each day points to
  plans/*.md                     the six earlier comment plans

Only days with status "published" are built. Empty URLs render nothing.
Missing scores render as "pending". Nothing is invented.
Needs Python 3 only; Pillow (optional) makes the 1200x630 social cards.
"""
import glob, html, json, os, re, shutil, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
args = sys.argv[1:]
def opt(name, default):
    return os.path.abspath(args[args.index(name) + 1]) if name in args else default
OUT = opt("--out", ROOT)
CONTENT = opt("--content", os.path.join(ROOT, "content"))
PREVIEW = "--preview" in args      # links end in index.html (for file previews)
e = html.escape

SITE = json.load(open(os.path.join(ROOT, "data/site.json")))
BENCH = json.load(open(os.path.join(ROOT, "data/benchmark.json")))
BASE = SITE["baseUrl"].rstrip("/") + "/"
IX = "index.html" if PREVIEW else ""
import hashlib
def _ver(f):
    return hashlib.md5(open(os.path.join(ROOT, "assets", f), "rb").read()).hexdigest()[:8]
CSSV, JSV = _ver("site.css"), _ver("site.js")
SERIES = "Day X of training AI from successful businesses"
SUB = "One true story. One lesson. One free AI skill."
FOLLOW = "Watch an untrained AI learn business one true story at a time, and get each skill free."
DISCLOSE = ("Training here means giving an AI written skills (a playbook) and testing what it does in public, "
            "with a human checking the work. It is not model fine-tuning, it uses no company's private data, "
            "and featured businesses have not endorsed or reviewed our AI or skills.")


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
            out.append(f"</{mode}>")
            mode = None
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


NAV = [("", "Home"), ("days/", "Skill library"), ("scoreboard/", "Scoreboard"), ("about/", "Rules")]


def L(root, p):
    return f"{root}{p}{IX}"


def page(path, title, desc, body, og="assets/og.png", ld=None):
    root = "../" * path.count("/")
    if path == "404.html":  # served at any depth, so use the site's absolute path
        root = "/" + BASE.split("://", 1)[1].split("/", 1)[1] if "/" in BASE.split("://", 1)[1] else "/"
    canon = BASE + path
    nav = "".join(f'<a href="{L(root, p)}"{" aria-current=\"page\"" if path == p else ""}>{n}</a>' for p, n in NAV)
    ldj = f'<script type="application/ld+json">{json.dumps(ld)}</script>\n' if ld else ""
    socials = []
    if SITE.get("instagram"):
        socials.append(f'<a {ext(SITE["instagram"])}>Instagram</a>')
    if SITE.get("youtube"):
        socials.append(f'<a {ext(SITE["youtube"])}>YouTube</a>')
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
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
<meta name="theme-color" content="#0B0D10">
<link rel="icon" href="{root}assets/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;600;800&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}assets/site.css?v={CSSV}">
{ldj}</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap bar">
<a class="brand" href="{L(root, '')}"><img src="{root}assets/logo.png" alt="" width="36" height="36"><span>Operators in Public</span></a>
<nav aria-label="Main">{nav}</nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap">
<p class="foot-brand">Operators in Public</p>
<p>{e(FOLLOW)} {" · ".join(socials)}</p>
<p class="fine"><strong>AI disclosure:</strong> {e(DISCLOSE)} Skills are general business ideas, not professional, financial or legal advice. Paid campaign clips are marked #ad.</p>
</div></footer>
<script src="{root}assets/site.js?v={JSV}" defer></script>
</body>
</html>
"""


def kick(t, small=False):
    return f'<p class="kick{" small" if small else ""}"><span class="tick"></span>{e(t)}</p>'


def score_txt(v):
    return "pending" if v is None else str(v)


# ---------- sections ----------
def day_card(d, root):
    r = d.get("receipt") or {}
    tags = " ".join(d.get("tags") or [])
    stat = f'<span class="cstat">{e(r["stat"])}</span>' if r.get("stat") else ""
    date = f'<span>{e(d["date"])}</span>' if d.get("date") else ""
    text = " ".join([d["business"], d["storyTitle"], d["lesson"], d["skillName"], tags]).lower()
    return (f'<a class="card glass" href="{L(root, "days/" + d["skillSlug"] + "/")}" '
            f'data-business="{e(d["business"].lower())}" data-category="{e((d.get("category") or "").lower())}" '
            f'data-type="{e((d.get("skillType") or "").lower())}" data-text="{e(text)} day {d["day"]}">'
            f'<span class="ckick">Day {d["day"]} · {e(d["business"])}</span>'
            f'<b class="ctitle">{e(d["storyTitle"])}</b>'
            f'<span class="clesson">{e(d["lesson"])}</span>{stat}'
            f'<span class="cmeta"><span>Skill: {e(d["skillName"])}</span>{date}</span></a>')


def how_steps():
    steps = [("Story", "One true story from a successful business, with a receipt you can check."),
             ("Lesson", "The move behind it, said in plain words."),
             ("Skill added", "The lesson becomes a written skill, added to the same AI. It keeps every skill from earlier days."),
             ("Benchmark", "Each week the AI runs the same business tasks as on Day 0, scored the same way, drops included.")]
    return '<ol class="flow">' + "".join(
        f'<li class="glass"><span class="fl">{e(t)}</span><p>{e(x)}</p></li>' for t, x in steps) + "</ol>"


def email_block():
    # PLACEHOLDER: no email provider chosen yet (data/site.json "emailProvider": null).
    # The form is disabled and submits nowhere. Wire it up only once a provider exists.
    return """<section class="band"><div class="wrap narrow">
<div class="glass panel email">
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


def home(days):
    root = ""
    cur = days[-1] if days else None
    n = len(days)
    if cur:
        curtxt = f'Day {cur["day"]}'
        latest = f'<a href="{L(root, "days/" + cur["skillSlug"] + "/")}">{e(cur["skillName"])}</a>'
    else:
        curtxt, latest = "Day 1 hasn't started", "None yet"
    d0 = (BENCH.get("day0") or {}).get("score")
    lb = latest_bench()
    if d0 is None:
        bench = "Pending: Day 0 baseline not run yet"
    elif lb and lb.get("score") is not None:
        bench = f'{lb["score"]} now vs {d0} on Day 0'
    else:
        bench = f"Day 0 baseline: {d0}"
    grid = ("\n".join(day_card(d, root) for d in reversed(days[-6:])) if days else
            '<div class="glass empty"><p>No days are published yet. Day 1 goes up here once its story, skill and proof are all ready the same day.</p></div>')
    ig = f'<a class="btn ghost" {ext(SITE["instagram"])}>Follow on Instagram</a>' if SITE.get("instagram") else ""
    body = f"""<section class="hero"><div class="wrap">
{kick("Operators in Public")}
<h1>{e(SERIES)}</h1>
<p class="lede">{e(SUB)}</p>
<p class="follow">{e(FOLLOW)}</p>
<dl class="stats glass">
<div><dt>Current day</dt><dd>{e(curtxt)}</dd></div>
<div><dt>Latest skill</dt><dd>{latest}</dd></div>
<div><dt>Skill stack</dt><dd>{n} skill{"" if n == 1 else "s"}</dd></div>
<div><dt>Benchmark vs Day 0</dt><dd>{e(bench)}</dd></div>
</dl>
<div class="cta"><a class="btn" href="{L(root, "days/")}">Open the skill library</a>{ig}</div>
</div></section>
<section class="band"><div class="wrap">
{kick("Latest days")}
<h2>New skills, newest first.</h2>
<div class="grid">{grid}</div>
</div></section>
<section class="band"><div class="wrap">
{kick("How it works")}
<h2>One AI. One skill a day. Same tests every week.</h2>
{how_steps()}
</div></section>
<section class="band"><div class="wrap narrow">
<div class="glass panel">
{kick("Honesty note")}
<p>{e(DISCLOSE)}</p>
<p class="muted">Day numbers count delivered days only. A missed or failed day pauses the count, and no score is shown before its test runs. <a href="{L(root, "about/")}">Read the rules</a>.</p>
</div></div></section>
{email_block()}
<section class="band"><div class="wrap">
{kick("Earlier plans")}
<h2>Free plans from our first clips.</h2>
<p class="muted sub">Before the daily series, six clips became five-step plans. They aren't part of the Day count.</p>
<a class="btn ghost" href="{L(root, "plans/")}">See the six plans</a>
</div></section>"""
    return page("", "Operators in Public: Day X of training AI from successful businesses",
                f"{SUB} {FOLLOW}", body,
                ld={"@context": "https://schema.org", "@type": "WebSite", "name": "Operators in Public", "url": BASE})


def library(days):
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
            '<div class="glass empty"><p>No days are published yet. Each day\'s skill appears here with its story, receipt and SKILL.md once that day is fully delivered.</p></div>')
    body = f"""<section class="hero small"><div class="wrap">
{kick("Skill library")}
<h1>Every day, every skill.</h1>
<p class="lede">Each card is one day: the business, the lesson, and the AI skill built from it.</p>
</div></section>
<section class="band tight"><div class="wrap">{filt}{grid}</div></section>"""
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
        skill = f"""<div class="glass panel skillmd">
<div class="phead"><span>SKILL.md</span><span class="pact"><button type="button" class="copy" data-copy="skillmd" hidden>Copy</button><a class="dl" href="SKILL.md" download="{e(d["skillSlug"])}-SKILL.md">Download .md</a></span></div>
<pre id="skillmd" tabindex="0"><code>{e(md)}</code></pre></div>"""
    else:
        skill = '<div class="glass panel"><p class="muted">This day\'s SKILL.md isn\'t posted yet.</p></div>'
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
<section><h2 class="sh">Receipt</h2><div class="glass panel receipt">{"".join(rec) or '<p class="muted">Receipt not posted yet.</p>'}</div></section>
<section><h2 class="sh">The skill: {e(d["skillName"])}</h2>
<div class="glass panel sheet">{kick("Plain-English version", True)}{sheet or '<p class="muted">Not posted yet.</p>'}</div>
{skill}</section>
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


def scoreboard(days):
    d0 = BENCH.get("day0") or {}
    weeks = BENCH.get("weeks") or []
    tasks = BENCH.get("tasks") or []
    if d0.get("score") is not None:
        runs = [{"label": "Day 0", "score": d0["score"]}] + weeks
        top = max([w.get("score") or 0 for w in runs] + [1])
        rows = "".join(f'<li><span class="wk">{e(w["label"])}</span><span class="barw"><span class="fill" style="width:{(w.get("score") or 0) / top * 100:.1f}%"></span></span><span class="sc">{score_txt(w.get("score"))}{" ↓" if w.get("regression") else ""}</span></li>' for w in runs)
        chart = f'<ol class="bars glass panel">{rows}</ol>'
    else:
        chart = '<div class="glass empty"><p>No benchmark has run yet. The Day 0 baseline runs before Day 1, and its tasks, rubric and setup go up here before any score is shown.</p></div>'
    tl = "".join(f"<li>{e(t)}</li>" for t in tasks)
    stack = "".join(f'<li><a href="{L("../", "days/" + x["skillSlug"] + "/")}"><span>Day {x["day"]}</span>{e(x["skillName"])}</a></li>' for x in days)
    body = f"""<section class="hero small"><div class="wrap">
{kick("Scoreboard")}
<h1>Same tests. Every week.</h1>
<p class="lede">The AI runs the same business tasks as on Day 0, with the same prompts and the same scoring. Drops are shown too.</p>
</div></section>
<section class="band tight"><div class="wrap narrow">
{chart}
<div class="two">
<div class="glass panel"><h2 class="sh">Benchmark tasks</h2>{f"<ol>{tl}</ol>" if tl else '<p class="muted">Posted with the Day 0 baseline.</p>'}</div>
<div class="glass panel"><h2 class="sh">Rubric, model and setup</h2>
<p><strong>Rubric:</strong> {e(BENCH.get("rubric") or "Posted with the Day 0 baseline.")}</p>
<p><strong>Model:</strong> {e(BENCH.get("model") or "Disclosed with the Day 0 baseline.")}</p>
<p><strong>Setup:</strong> {e(BENCH.get("setup") or "Disclosed with the Day 0 baseline.")}</p>
<p class="fine">Any change to tasks, rubric, model or setup is announced and re-baselined, never swapped in quietly.</p></div>
</div>
<div class="glass panel"><h2 class="sh">Current skill stack</h2>{f'<ol class="stack">{stack}</ol>' if stack else '<p class="muted">Empty. The AI starts with no skills.</p>'}</div>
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
    items = "".join(f'<div class="glass panel"><h2 class="sh">{e(t)}</h2><p>{e(x)}</p></div>' for t, x in rules)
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


def plans():
    ps = [parse_plan(os.path.join(ROOT, "plans", f"{k}.md")) for k in PLAN_ORDER]
    cards = "".join(
        f'<a class="card glass" href="{L("../", "plans/" + p["id"] + "/")}"><span class="ckick">Plan · {e(p["word"])}</span>'
        f'<b class="ctitle">{e(p["title"])}</b><span class="clesson">{e(p["promise"])}</span>'
        f'<span class="cmeta"><span>5 steps · {PLAN_TIME[p["id"]]}</span></span></a>' for p in ps)
    body = f"""<section class="hero small"><div class="wrap">
{kick("Earlier plans")}
<h1>Six free plans from our first clips.</h1>
<p class="lede">Each takes one move from a real operator and turns it into five steps. They came before the daily series and aren't part of the Day count.</p>
</div></section>
<section class="band tight"><div class="wrap"><div class="grid">{cards}</div></div></section>"""
    out = [("plans/", page("plans/", "Earlier plans · Operators in Public",
                           "Six free five-step business plans from the first Operators in Public clips.", body))]
    root = "../../"
    for i, p in enumerate(ps):
        h, n = "", 0
        for b in p["blocks"]:
            inner = md_html("\n".join(b["lines"]))
            if not b["h"]:
                h += f'<div class="glass panel story">{kick("The story", True)}{inner}</div>'
            elif b["h"].startswith("Step"):
                n += 1
                h += f'<section class="step"><span class="snum">{n:02d}</span><div><h3>{e(re.sub(r"^Step \d\.\s*", "", b["h"]))}</h3>{inner}</div></section>'
            else:
                h += f'<div class="glass panel measure"><h3>{e(b["h"])}</h3>{inner}</div>'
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
    fonts = {"b": ["/usr/share/fonts/opentype/inter/Inter-ExtraBold.otf", "/usr/share/fonts/opentype/inter/Inter-Bold.otf",
                   "/usr/share/fonts/truetype/liberation/LiberationSans-Bold.ttf"],
             "r": ["/usr/share/fonts/opentype/inter/Inter-Regular.otf",
                   "/usr/share/fonts/truetype/liberation/LiberationSans-Regular.ttf"],
             "m": ["/usr/share/fonts/truetype/liberation/LiberationMono-Bold.ttf",
                   "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"]}
    def F(k, size):
        for f in fonts[k]:
            if os.path.isfile(f):
                return ImageFont.truetype(f, size)
        return ImageFont.load_default()
    W, H = 1200, 630
    im = Image.new("RGB", (W, H), (11, 13, 16))
    d = ImageDraw.Draw(im, "RGBA")
    d.rounded_rectangle((48, 48, W - 48, H - 48), 28, fill=(13, 18, 25, 220), outline=(255, 255, 255, 46), width=2)
    d.rectangle((96, 112, 140, 117), fill=(255, 92, 26))
    d.text((156, 100), top.upper(), font=F("m", 26), fill=(167, 173, 184))
    def wrap(t, f, w):
        out, cur = [], ""
        for word in t.split():
            nxt = (cur + " " + word).strip()
            if d.textlength(nxt, font=f) > w and cur:
                out.append(cur); cur = word
            else:
                cur = nxt
        return out + ([cur] if cur else [])
    y, tf, lf = 160, F("b", 58), F("r", 30)
    for ln in wrap(title, tf, W - 200)[:3]:
        d.text((96, y), ln, font=tf, fill=(255, 255, 255)); y += 68
    y += 16
    for ln in wrap(line2, lf, W - 200)[:2]:
        d.text((96, y), ln, font=lf, fill=(167, 173, 184)); y += 40
    d.text((96, H - 120), line3, font=F("m", 28), fill=(255, 92, 26))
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
    # clear generated folders so an unpublished or removed day leaves no page behind
    for d in ("days", "scoreboard", "about", "skills"):
        shutil.rmtree(os.path.join(OUT, d), ignore_errors=True)
    for f in glob.glob(os.path.join(OUT, "plans", "*", "")):
        shutil.rmtree(f, ignore_errors=True)
    if OUT != ROOT:
        shutil.copytree(os.path.join(ROOT, "assets"), os.path.join(OUT, "assets"), dirs_exist_ok=True)
    write("", home(days))
    write("days/", library(days))
    urls = ["", "days/", "scoreboard/", "about/", "plans/"]
    for i, d in enumerate(days):
        html_s, md = day_page(d, i, days)
        write(f"days/{d['skillSlug']}/", html_s)
        if md:
            write(f"days/{d['skillSlug']}/SKILL.md", md)
        card_png(os.path.join(OUT, "days", d["skillSlug"], "og.png"), f"Day {d['day']} · {d['business']}",
                 d["lesson"], f"Skill: {d['skillName']}", "Operators in Public")
        urls.append(f"days/{d['skillSlug']}/")
    write("scoreboard/", scoreboard(days))
    write("about/", about())
    for rel, text in plans():
        write(rel, text)
        if rel.endswith("/") and rel != "plans/":
            urls.append(rel)
    card_png(os.path.join(OUT, "assets", "og.png"), "Operators in Public", SERIES, SUB, "One free AI skill a day")
    write("404.html", page("404.html", "Not found · Operators in Public", "Page not found.",
          f'<section class="hero small"><div class="wrap">{kick("404")}<h1>That page isn\'t here.</h1>'
          f'<div class="cta"><a class="btn" href="{e(BASE)}">Back home</a></div></div></section>'))
    write("sitemap.xml", '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
          + "".join(f"<url><loc>{e(BASE + u)}</loc></url>\n" for u in urls) + "</urlset>\n")
    write("robots.txt", f"User-agent: *\nAllow: /\nSitemap: {BASE}sitemap.xml\n")
    open(os.path.join(OUT, ".nojekyll"), "w").close()
    print(f"built: {len(days)} published day(s), 6 earlier plans -> {OUT}")


main()
