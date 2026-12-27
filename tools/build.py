#!/usr/bin/env python3
"""Build the Operators in Public static site from the plan files.
Usage: gen.py PLANS_DIR OUT_DIR
"""
import html, os, re, sys

PLANS, OUT = sys.argv[1], sys.argv[2]
BASE = os.environ.get("BASE", "/operators-in-public/")
PREVIEW = os.environ.get("PREVIEW") == "1"
IX = "index.html" if PREVIEW else ""
ORDER = ["rule", "price", "undo", "circle", "timing", "fear"]
SHORT = {"rule": "Interruptions", "price": "Pricing", "undo": "Trust",
         "circle": "Privacy", "timing": "Messaging", "fear": "Sales"}
TIME = {"rule": "About 30 min", "price": "About 1 hour", "undo": "About 45 min",
        "circle": "About 45 min", "timing": "About 45 min", "fear": "About 1 hour"}
IG = "https://www.instagram.com/operatorsinpublic/"
YT = "https://www.youtube.com/@OperatorsInPublic"
e = html.escape


def parse(path):
    raw = open(path, encoding="utf-8").read().splitlines()
    word = raw[0].split(":", 1)[1].strip()
    i = next(k for k, l in enumerate(raw) if l.strip() and l.strip() == l.strip().upper()
             and l.strip().startswith("THE "))
    title = raw[i].strip().title().replace("'S", "'s")
    promise = raw[i + 1].strip()
    blocks, cur = [], None
    foot = ""
    for l in raw[i + 2:]:
        s = l.strip()
        if not s:
            continue
        if s.startswith("Follow @operatorsinpublic"):
            continue
        if s.startswith("Based on"):
            foot = s
            continue
        if re.match(r"^Step \d\.", s) or s == "How you'll know it's working":
            cur = {"h": s, "lines": []}
            blocks.append(cur)
            continue
        if cur is None:
            cur = {"h": None, "lines": []}
            blocks.append(cur)
        cur["lines"].append(s)
    return {"id": os.path.basename(path)[:-3], "word": word, "title": title,
            "promise": promise, "blocks": blocks, "foot": foot}


def lines_html(ls):
    o, lst = "", []
    def flush():
        nonlocal o, lst
        if lst:
            o += "<ul>" + "".join(f"<li>{e(x)}</li>" for x in lst) + "</ul>"
            lst = []
    for l in ls:
        if l.startswith("- "):
            lst.append(l[2:])
        else:
            flush()
            o += f"<p>{e(l)}</p>"
    flush()
    return o


def md(p):
    out = [f"# {p['title']}", "", p["promise"], ""]
    for b in p["blocks"]:
        if b["h"]:
            out += [f"## {b['h']}", ""]
        out += b["lines"] + [""]
    out += ["---", "", p["foot"], "",
            "From Operators in Public: https://www.instagram.com/operatorsinpublic/", ""]
    return "\n".join(out)


SEARCH = '<meta name="claude:search" content="Preview of the Operators in Public website: a dark, glass-panel site with free five-step business skills (RULE, PRICE, UNDO, CIRCLE, TIMING, FEAR) drawn from real operator stories. Each skill has its own page with steps and a way to measure it. A creator site or lead-magnet library.">\n'


def page(title, desc, body, root, active=""):
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(title)}</title>
{SEARCH if PREVIEW else ""}<meta name="description" content="{e(desc)}">
<meta property="og:title" content="{e(title)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{root}assets/logo.png">
<meta name="theme-color" content="#0a0e14">
<link rel="icon" href="{root}assets/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Archivo:wght@500;700;900&family=JetBrains+Mono:wght@500;700&display=swap" rel="stylesheet">
<link rel="stylesheet" href="{root}assets/site.css">
</head>
<body>
<a class="skip" href="#main">Skip to content</a>
<header class="top"><div class="wrap bar">
<a class="brand" href="{root}{IX}"><img src="{root}assets/logo.png" alt="" width="40" height="40"><span>Operators<br>in Public</span></a>
<nav aria-label="Main"><a href="{root}{IX}#skills"{' aria-current="page"' if active=='skills' else ''}>Skills</a><a href="{root}{IX}#how">How it works</a><a href="{IG}" rel="noopener">Instagram</a><a href="{YT}" rel="noopener">YouTube</a></nav>
</div></header>
<main id="main">
{body}
</main>
<footer class="foot"><div class="wrap">
<p class="foot-brand">Operators in Public</p>
<p>Real operators, real moves, broken down so you can use them. Follow <a href="{IG}" rel="noopener">@operatorsinpublic</a> on Instagram and <a href="{YT}" rel="noopener">YouTube</a>.</p>
<p class="fine">Skills here are general ideas for your business, not professional, financial or legal advice. Clips from paid campaigns are marked #ad.</p>
</div></footer>
</body>
</html>
"""


def card(p, n):
    return (f'<a class="card glass" href="skills/{p["id"]}/{IX}">'
            f'<span class="kick">Skill {n:02d} · {e(SHORT[p["id"]])}</span>'
            f'<b class="word">{e(p["word"])}</b>'
            f'<span class="ctitle">{e(p["title"])}</span>'
            f'<span class="cprom">{e(p["promise"])}</span>'
            f'<span class="meta">5 steps · {e(TIME[p["id"]])} <i aria-hidden="true">→</i></span></a>')


def main():
    plans = [parse(os.path.join(PLANS, f"{k}.md")) for k in ORDER]
    os.makedirs(OUT, exist_ok=True)
    cards = "\n".join(card(p, i + 1) for i, p in enumerate(plans))
    home = f"""<section class="hero"><div class="wrap">
<p class="kick"><span class="dash"></span>What entrepreneurs are actually doing</p>
<h1>Steal the move,<br><em>not the hype.</em></h1>
<p class="lede">Operators in Public breaks down what real founders and builders do, then turns each move into a short skill you can run in your own business this week.</p>
<div class="cta"><a class="btn" href="#skills">Get the skills</a><a class="btn ghost" href="{IG}" rel="noopener">Follow on Instagram</a></div>
</div></section>
<section class="band" id="skills"><div class="wrap">
<p class="kick"><span class="dash"></span>Free skills</p>
<h2>Saw a word in one of our videos?<br>Open its skill here.</h2>
<p class="sub">Each one takes a single move from a real operator and turns it into five steps, with a way to tell whether it's working.</p>
<div class="grid">
{cards}
</div>
</div></section>
<section class="band" id="how"><div class="wrap">
<p class="kick"><span class="dash"></span>How it works</p>
<h2>Two posts per story.</h2>
<div class="two">
<div class="glass panel"><span class="num">01</span><h3>The Clip</h3><p>A sharp moment from a founder or operator, credited and tagged, from paid clipping campaigns or footage we have permission to use.</p></div>
<div class="glass panel"><span class="num">02</span><h3>The Breakdown</h3><p>Our own take on what they did, why it worked, and the move you can copy. Every breakdown comes with a skill on this site.</p></div>
</div>
<ul class="rules">
<li>Only permitted or campaign footage, and every original is credited.</li>
<li>Breakdowns are original commentary, never reuploads.</li>
<li>Paid clips are disclosed with #ad.</li>
<li>Numbers are shown honestly, wins and misses.</li>
</ul>
</div></section>"""
    open(os.path.join(OUT, "index.html"), "w").write(page(
        "Operators in Public: free skills from real operators",
        "Real operators, real moves, broken down into five-step skills you can use in your own business.",
        home, "", "home"))

    for i, p in enumerate(plans):
        d = os.path.join(OUT, "skills", p["id"])
        os.makedirs(d, exist_ok=True)
        body, n = "", 0
        for b in p["blocks"]:
            if not b["h"]:
                body += f'<div class="glass story"><p class="kick small">The story</p>{lines_html(b["lines"])}</div>'
            elif b["h"].startswith("Step"):
                n += 1
                t = re.sub(r"^Step \d\.\s*", "", b["h"])
                body += (f'<section class="step"><span class="snum">{n:02d}</span><div>'
                         f'<h3>{e(t)}</h3>{lines_html(b["lines"])}</div></section>')
            else:
                body += f'<div class="glass measure"><h3>{e(b["h"])}</h3>{lines_html(b["lines"])}</div>'
        prev = plans[i - 1] if i > 0 else None
        nxt = plans[i + 1] if i + 1 < len(plans) else None
        pn = '<nav class="pn" aria-label="More skills">'
        pn += (f'<a href="../{prev["id"]}/{IX}"><span>Previous</span>{e(prev["word"])}</a>' if prev else "<span></span>")
        pn += (f'<a class="r" href="../{nxt["id"]}/{IX}"><span>Next</span>{e(nxt["word"])}</a>' if nxt else "<span></span>")
        pn += "</nav>"
        art = f"""<article class="wrap skill">
<a class="back" href="../../{IX}#skills">← All skills</a>
<p class="kick"><span class="dash"></span>Skill {i+1:02d} · {e(p["word"])}</p>
<h1>{e(p["title"])}</h1>
<p class="lede">{e(p["promise"])}</p>
<p class="meta">5 steps · {e(TIME[p["id"]])} · <a href="{p["id"]}.md" download>Download as Markdown</a></p>
{body}
<p class="disc">{e(p["foot"])}</p>
{pn}
</article>"""
        open(os.path.join(d, "index.html"), "w").write(page(
            f'{p["title"]} · Operators in Public', p["promise"], art, "../../", "skills"))
        open(os.path.join(d, f'{p["id"]}.md'), "w").write(md(p))

    open(os.path.join(OUT, "404.html"), "w").write(page(
        "Not found · Operators in Public", "Page not found.",
        '<section class="hero"><div class="wrap"><p class="kick"><span class="dash"></span>404</p>'
        '<h1>That page isn\'t here.</h1><div class="cta"><a class="btn" href="'+BASE+'">Back to the skills</a></div></div></section>',
        BASE, ""))
    open(os.path.join(OUT, ".nojekyll"), "w").write("")
    print("built", len(plans), "skills")


main()
