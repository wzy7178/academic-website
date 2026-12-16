"""Build a portable static site using only the Python standard library."""
import json
import shutil
from html import escape
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "dist"


def load(name):
    return json.loads((ROOT / "content" / f"{name}.json").read_text())


papers = {p["id"]: p for p in load("papers")}
groups = load("workflow")
stories = {story["id"]: story for story in load("research")}
news = load("news")
scholar = "https://scholar.google.com/citations?user=rbKgZtoAAAAJ"
email = "mailto:zywei@umd.edu"


def link(url, label, style=""):
    return f'<a class="{style}" href="{escape(url, quote=True)}">{escape(label)}</a>'


MARKS = {"*": "Co-first author (equal contribution)", "†": "Corresponding author"}


def role_mark(symbol):
    return f'<sup class="role-mark" title="{MARKS[symbol]}">{symbol}</sup>'


AUTHOR_KEY = '<small class="author-key">' + ' &nbsp; '.join(
    f'{role_mark(symbol)} {label}' for symbol, label in MARKS.items()
) + '</small>' 


def citation(p):
    names = []
    for author in p["authors"].split(", "):
        name = author.rstrip("*†")
        symbols = author[len(name):]
        formatted = '<strong class="self-author" title="Zhi-Yuan Wei">ZYW</strong>' if name == "Z.-Y. Wei" else escape(name)
        if symbols:
            formatted += "".join(role_mark(symbol) for symbol in symbols)
        names.append(formatted)
    note = escape(p.get("author_note", ""))
    metadata = [escape(p["venue"])]
    for resource in p.get("resources", []):
        label = resource["label"]
        metadata.append(link(resource["url"], label) if resource.get("url") else escape(label))
    return f'<div class="byline">{", ".join(names)} <small>{note}</small></div><small class="venue">{" · ".join(metadata)}</small>'


def results_and_figures(key):
    story = stories[key]
    paragraphs = ''.join(f'<p>{text}</p>' for text in story["paragraphs"])
    images = ''.join(
        f'<a href="../figures/{name}"><img loading="lazy" src="../figures/{name}" '
        f'alt="Figure {number} from {escape(story["title"])}"></a>'
        for number, name in enumerate(story["figures"], 1)
    )
    caption = f'<figcaption>{story["caption"]}</figcaption>' if story["caption"] else ""
    return f'<details class="results"><summary>Results and figures</summary><div class="story">{paragraphs}<figure>{images}{caption}</figure></div></details>'


def research_paper(key):
    p = papers[key]
    return f'<article class="topic-paper" id="project-{key}">{paper_figure(p, "../")}<div>{link(p["url"], p["title"])}{citation(p)}</div>{results_and_figures(key)}</article>'


def updates(items):
    rows = []
    for item in items:
        sources = []
        if "paper" in item:
            sources.append(link(papers[item["paper"]]["url"], papers[item["paper"]]["venue"]))
        if "link" in item:
            sources.append(link(item["link"], item["label"]))
        title = escape(item["title"])
        if "inline_label" in item:
            label = item["inline_label"]
            title = title.replace(escape(label), link(item["inline_url"], label), 1)
        rows.append(f'<li><small>{escape(item["date"])}</small><div>{title} {" · ".join(sources)}</div></li>')
    return '<ul class="updates">' + ''.join(rows) + '</ul>'


def paper_figure(p, base):
    source = base + "figures/" + p["figure"]
    return f'<a class="paper-figure" href="{source}" aria-label="Open figure for {escape(p["title"])}"><img loading="lazy" src="{source}" alt=""></a>'


def step_label(group):
    return f'<span class="step-label">{group["step"]}</span> ' if "step" in group else ""


def workflow_map():
    nodes = []
    for group in groups:
        if "step" not in group:
            continue
        gid = group["id"]
        title = "Measurement" if gid == "measure" else group["title"]
        label = escape(title)
        formula = f'<em>{group["formula"]}</em>' if "formula" in group else ""
        nodes.append(f'<div class="map-stage {gid}">{step_label(group)}<span>{label}</span>{formula}</div>')
    nodes.append(f'<div class="noise-channel"><span>Noise</span><em>ρ ↦ ℰ(ρ)</em></div>')
    return '<div class="simulation-map" role="group" aria-label="Quantum simulation workflow">' + ''.join(nodes) + '</div>'


def research_directory():
    boxes = []
    for group in groups:
        heading = link("#" + group["id"], group["title"])
        topics = group.get("subtopics", [])
        if not topics:
            boxes.append(heading)
            continue
        items = ''.join(f'<li>{link("#" + topic["id"], topic["title"])}</li>' for topic in topics)
        boxes.append(f'<div class="topic-box" data-theme="{group["id"]}"><div>{step_label(group)}{heading}</div><ul>{items}</ul></div>')
    return '<nav class="research-directory" aria-label="Research topics">' + ''.join(boxes) + '</nav>'


def homepage():
    panels = []
    for group in groups:
        if not group["selected"]:
            continue
        title = escape(group["title"])
        entries = []
        for key in group["selected"]:
            p = papers[key]
            theory = link(papers[p["theory"]]["url"], "Theory paper") if "theory" in p else ""
            entries.append(f'''<li class="illustrated">{paper_figure(p, "")}<div><a href="research/index.html#project-{key}">{escape(p["title"])}</a>
{citation(p)}{theory}</div></li>''')
        panels.append(f'<section class="work-row" data-theme="{group["id"]}"><h3>{step_label(group)}{title}</h3><ul>{"".join(entries)}</ul></section>')
    return f'''<section class="profile"><img src="portrait.webp" alt="Zhi-Yuan Wei" width="1176" height="1500">
<div><h1>Zhi-Yuan Wei <span lang="zh">魏志远</span></h1>
<p>I develop theory and algorithms for quantum simulation. I work with Alexey Gorshkov at JQI and QuICS at the University of Maryland. I also go by Julian.</p>

<p>I did my PhD with Ignacio Cirac at the Max Planck Institute of Quantum Optics and the Technical University of Munich.</p>
<p class="contact">{link(email,"zywei@umd.edu")} · {link(scholar,"Google Scholar")} · {link("https://www.linkedin.com/in/zhi-yuan-wei-049ba6ab/","LinkedIn")} · {link("cv.pdf","CV (PDF)")} · {link("#news","News")}</p></div></section>
<section id="news"><h2>News</h2>{updates([item for item in news if item.get("home")])}<details class="news-history"><summary>More updates</summary>{updates([item for item in news if not item.get("home")])}</details></section>
<section class="core-question"><h2>How can we design more efficient quantum simulations?</h2>
<p>A quantum simulator uses one controllable quantum system to study another. It lets us follow dynamics that are difficult to calculate on a classical computer. On today’s devices, noise limits how far we can follow that evolution, making efficient simulation design essential.</p>
<p>I develop theory and design algorithms for the full quantum simulation workflow. My goal is to make quantum simulations <strong>more efficient, reliable, and intelligent</strong>.</p>
<p>Some of these methods also apply to quantum computing, sensing, and error correction.</p></section>
<section id="workflow"><h2>The quantum simulation workflow</h2><p>My research is organized around the quantum simulation workflow.</p>{workflow_map()}
</section>
<section id="selected"><h2>Selected work</h2>{AUTHOR_KEY}{"".join(panels)}</section>
'''


def research():
    sections = []
    for group in groups:
        topics = []
        for topic in group.get("subtopics", []):
            entries = ''.join(research_paper(key) for key in topic["papers"])
            topics.append(f'''<section class="subtopic" id="{topic["id"]}"><h3>{escape(topic["title"])}</h3>
{entries}</section>''')
        if not topics:
            topics = [research_paper(key) for key, story in stories.items() if story["group"] == group["id"]]
        if group["id"] == "measure":
            sections.append('<span id="noise"></span>')
        intro = f'<p class="theme-intro">{escape(group["intro"])}</p>' if "intro" in group else ""
        sections.append(f'<section class="group research-theme" data-theme="{group["id"]}" id="{group["id"]}"><h2>{step_label(group)}{escape(group["title"])}</h2>{intro}{"".join(topics)}</section>')
    return f'<script defer src="../research.js"></script><h1>Research</h1><p class="research-intro">I develop theory and algorithms for quantum simulation. My research is organized around the stages of a simulation, from preparing a quantum state to learning from measurement data.</p><p>My publication list is on {link(scholar, "Google Scholar")}. Here I group my papers by research topic.</p>{research_directory()}{AUTHOR_KEY}'  + ''.join(sections)


def publications():
    preprints = [p for p in papers.values() if p["venue"].startswith("arXiv:")]
    published = [p for p in papers.values() if not p["venue"].startswith("arXiv:")]
    years = sorted({p["year"] for p in published}, reverse=True)
    sections = [("preprints", "Preprints", preprints)] + [
        (f"year-{year}", str(year), [p for p in published if p["year"] == year]) for year in years
    ]
    jumps = " · ".join(link("#" + anchor, label) for anchor, label, items in sections if items)
    rows = [f'<h1 id="recent">Publications</h1><p id="selected">{link("../index.html#selected", "Selected work")} · {link(scholar, "Google Scholar")}</p>',
            f'<nav id="by-year" class="year-links" aria-label="Publication sections">{jumps}</nav>', AUTHOR_KEY]
    for anchor, label, items in sections:
        if not items:
            continue
        rows.append(f'<section class="group" id="{anchor}"><h2>{label}</h2>')
        for p in items:
            key = p["id"]
            companion = ""
            if "companion" in p:
                companion = link(papers[p["companion"]]["url"], "80-qubit experiment")
            rows.append(f'''<article class="paper illustrated" id="{key}">{paper_figure(p, "../")}<div id="paper-{key}">
{link(p["url"],p["title"])}{citation(p)}<small>{companion}</small>{results_and_figures(key)}</div></article>''')
        rows.append('</section>')
    return ''.join(rows)


def page(slug, title, body):
    base = "../" if slug else ""
    nav = []
    for key in ["", "research"]:
        active = ' aria-current="page"' if key == slug else ""
        href = f"{base}{key}/index.html" if key else f"{base}index.html"
        nav.append(f'<a href="{href}"{active}>{key.title() or "Home"}</a>')
    nav.append(link(base+"cv.pdf","CV (PDF)"))
    # Every page shares the same header: name on the left, navigation on the right.
    brand = link(base+"index.html", "Zhi-Yuan Wei", "brand")
    desc = "Research by Zhi-Yuan (Julian) Wei on quantum state preparation, Hamiltonian dynamics, measurement, and noise."
    html = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(title)} · Zhi-Yuan Wei</title><meta name="description" content="{desc}"><link rel="stylesheet" href="{base}style.css"></head>
<body><a class="skip" href="#main">Skip to content</a><header><div class="bar">{brand}<nav aria-label="Main navigation">{''.join(nav)}</nav></div></header>
<main id="main" class="{'inner' if slug else 'home'}">{body}</main><footer><span>Zhi-Yuan (Julian) Wei · University of Maryland</span><div>{link(email,"Email")}{link(scholar,"Google Scholar")}</div></footer></body></html>'''
    target = OUT / slug
    target.mkdir(parents=True,exist_ok=True)
    (target / "index.html").write_text(html)


def build():
    shutil.copytree(ROOT / "public", OUT, dirs_exist_ok=True)
    page("", "Quantum many-body research", homepage())
    page("research", "Research", research())
    page("publications", "Publications", publications())
    # Preserve existing news links after moving news into the homepage.
    news_dir = OUT / "news"
    news_dir.mkdir(exist_ok=True)
    (news_dir / "index.html").write_text('<!doctype html><meta charset="utf-8"><title>News</title><meta http-equiv="refresh" content="0;url=../index.html#news"><a href="../index.html#news">News</a>')
    for alias in ("about", "home"):
        target = OUT / alias
        target.mkdir(exist_ok=True)
        (target / "index.html").write_text('<!doctype html><meta charset="utf-8"><title>Zhi-Yuan Wei</title><meta http-equiv="refresh" content="0;url=../index.html"><a href="../index.html">Home</a>')



if __name__ == "__main__":
    build()
