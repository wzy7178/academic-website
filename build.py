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


def citation(p, research_path):
    names = []
    for author in p["authors"].split(", "):
        name = author.rstrip("*†")
        symbols = author[len(name):]
        formatted = '<strong class="self-author" title="Zhi-Yuan Wei">ZYW</strong>' if name == "Z.-Y. Wei" else escape(name)
        if symbols:
            formatted += "".join(role_mark(symbol) for symbol in symbols)
        if name == "Z.-Y. Wei" and p.get("alphabetical_cofirst"):
            formatted += f'&nbsp;<small>({role_mark("*")}: alphabetical order)</small>'
        names.append(formatted)
    metadata = [escape(p["venue"])]
    for resource in p.get("resources", []):
        label = resource["label"]
        metadata.append(link(resource["url"], label) if resource.get("url") else escape(label))
    if "theory" in p:
        theory = papers[p["theory"]]
        metadata.append(link(research_path + "#project-" + theory["id"], f'Related theory paper ({theory["venue"]})'))
    return f'<div class="byline">{", ".join(names)}</div><small class="venue">{" · ".join(metadata)}</small>'


def results_and_figures(key, base="../"):
    story = stories[key]
    paragraphs = ''.join(f'<p>{text}</p>' for text in story["paragraphs"])
    images = ''.join(
        f'<a href="{base}figures/{name}"><img loading="lazy" src="{base}figures/{name}" '
        f'alt="Figure {number} from {escape(story["title"])}"></a>'
        for number, name in enumerate(story["figures"], 1)
    )
    caption = f'<figcaption>{story["caption"]}</figcaption>' if story["caption"] else ""
    return f'<details class="results"><summary>Results and figures</summary><div class="story">{paragraphs}<figure>{images}{caption}</figure></div></details>'


def research_paper(key):
    p = papers[key]
    return f'<article class="topic-paper" id="project-{key}">{paper_figure(p, "../")}<div>{link(p["url"], p["title"])}{citation(p, "")}</div>{results_and_figures(key)}</article>'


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


WORKFLOW_DESCRIPTION = (
    "In a typical quantum simulation, an initial state is prepared, the system evolves, "
    "and measurements yield data. Noise can affect all three steps. "
    "The data are then analyzed to learn about the underlying physics."
)


def workflow_map():
    nodes = []
    for group in groups:
        if "step" not in group:
            continue
        gid = group["id"]
        title = "Measurement" if gid == "measure" else group["title"]
        label = link("research/index.html#" + gid, title)
        nodes.append(f'<div class="map-stage {gid}">{step_label(group)}<span>{label}</span></div>')
    nodes.append(f'<div class="noise-channel"><span><a href="research/index.html#measure">Noise</a></span></div>')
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
            entries.append(f'''<li class="illustrated">{paper_figure(p, "")}<div>{link(p["url"], p["title"])}
{citation(p, "research/index.html")}{results_and_figures(key, base="")}</div></li>''')
        panels.append(f'<section class="work-row" data-theme="{group["id"]}"><h3>{step_label(group)}{title}</h3><ul>{"".join(entries)}</ul></section>')
    return f'''<section class="profile"><img src="portrait.webp" alt="Zhi-Yuan Wei" width="1176" height="1500">
<div><h1>Zhi-Yuan Wei <span lang="zh">魏志远</span></h1>
<p>I develop <strong>theory and algorithms for quantum simulation</strong>. I’m a postdoctoral associate at the University of Maryland, where I work with Alexey Gorshkov at the Joint Quantum Institute (JQI) and the Joint Center for Quantum Information and Computer Science (QuICS). I also go by Julian.</p>

<p>I did my PhD with Ignacio Cirac at the Max Planck Institute of Quantum Optics and the Technical University of Munich.</p>
<p class="contact">{link(email,"zywei@umd.edu")} · {link(scholar,"Google Scholar")} · {link("https://www.linkedin.com/in/zhi-yuan-wei-049ba6ab/","LinkedIn")} · {link("cv.pdf","CV (PDF)")} · {link("#news","News")}</p></div></section>
<section id="news"><h2>Selected news</h2>{updates([item for item in news if item.get("home")])}<details class="news-history"><summary>More updates</summary>{updates([item for item in news if not item.get("home")])}</details></section>
<section class="core-question" aria-labelledby="motivation">
<h2 id="motivation">What drives my research</h2>
<p>Many of the most important open questions in physics and chemistry hinge on understanding how quantum particles behave collectively. As they interact, they can become so entangled that even the most powerful classical computers struggle to follow their evolution. Quantum simulation offers a way to study these dynamics in the lab by using one controllable quantum system to mimic another.</p>
<p>But quantum simulation faces a major challenge of its own. Noise in today’s devices can overwhelm the signal before the phenomenon of interest has time to develop. While experimentalists work to reduce that noise, the limited time available raises a question for theorists like me.</p>
<p class="research-question"><strong>How can we make quantum simulations as efficient as possible?</strong></p>
<p>I approach this question by developing theory and algorithms for every stage of the <a href="#workflow">quantum simulation workflow</a> shown below. My goal is to make quantum simulations <strong>more efficient, reliable, and intelligent</strong>. Some of the ideas we develop along the way also turn out to be useful in quantum computing, networking, sensing, and error correction.</p>
</section>
<section id="workflow">
<h2>The quantum simulation workflow</h2>
<p>{WORKFLOW_DESCRIPTION}</p>
{workflow_map()}
</section>
<section id="selected"><div class="section-heading"><h2>Selected work</h2><a href="research/index.html">All research by topic →</a></div>{AUTHOR_KEY}{"".join(panels)}</section>
'''


def activities():
    award_url = "https://www.jqi.umd.edu/news/jqi-researchers-win-umds-quantum-technology-invention-year"
    return f'''<div class="activities">
<h1>Academic activities</h1>
<h2 id="funding">Research funding</h2>
<p>I am the principal investigator on three seed grants at the University of Maryland.</p>
<dl>
<dt>2027</dt><dd>Institute for Robust Quantum Simulation (RQS) · Two seed awards of $8,000 each</dd>
<dt>2026</dt><dd>Joint Center for Quantum Information and Computer Science (QuICS) · $25,000 seed grant</dd>
</dl>
<h2>Invited colloquia and seminars</h2>
<dl class="venues">
<dt>Dec 2026</dt><dd><span>University of Rhode Island (colloquium)</span><span>Infleqtion</span></dd>
<dt>Nov 2026</dt><dd><span>Google Quantum AI</span></dd>
<dt>Oct 2026</dt><dd><span>University of Chicago</span></dd>
<dt>Jul 2026</dt><dd><span>Harvard University</span></dd>
<dt>Apr 2026</dt><dd><span>Princeton University</span><span>University of California, Santa Barbara</span><span>IQM Quantum Computers</span><span>Stony Brook University</span></dd>
<dt>Mar 2026</dt><dd><span>University of Colorado Boulder</span><span>Quantinuum</span></dd>
<dt>Apr 2025</dt><dd><span>Virginia Tech</span></dd>
<dt>Mar 2025</dt><dd><span>Caltech</span></dd>
<dt>Oct 2024</dt><dd><span>JQI–QuICS–CMTC Friday Quantum Seminar, Maryland</span></dd>
<dt>Sep 2024</dt><dd><span>Leiden University</span></dd>
<dt>Jul 2024</dt><dd><span>Tsinghua University</span></dd>
<dt>May 2024</dt><dd><span>Niels Bohr Institute</span></dd>
<dt>Nov 2023</dt><dd><span>Freie Universität Berlin</span></dd>
<dt>Aug 2023</dt><dd><span>Tsinghua University</span><span>Institute of Physics, Beijing</span></dd>
<dt>Jan 2023</dt><dd><span>Harvard University</span><span>QuEra Computing</span></dd>
<dt>Nov 2022</dt><dd><span>LMU Munich</span></dd>
<dt>Nov 2021</dt><dd><span>Perimeter Institute</span></dd>
</dl>
<h2>Conference and workshop talks</h2>
<dl class="venues">
<dt>2021–26</dt><dd><span>APS March Meeting / Global Physics Summit</span></dd>
<dt>May 2026</dt><dd><span>UMBC Workshop on Natural and Engineered Complex Quantum Systems</span><span>National Quantum Laboratory (QLab) Meeting</span></dd>
<dt>Jun 2024</dt><dd><span>Cal-Bay Quantum School</span></dd>
<dt>May 2024</dt><dd><span>QUANTUMatter International Conference</span></dd>
<dt>Apr 2022</dt><dd><span>Quantum Alliance PhD Conference</span><span>Workshop on Simulating Quantum Many-Body Systems on NISQ Computers, MPI-PKS</span></dd>
<dt>Mar 2021</dt><dd><span>ICFO–IMPRS Joint Workshop</span></dd>
<dt>Dec 2020</dt><dd><span>WE-Heraeus Seminar on Exploring Quantum Many-Body Systems with Ultracold Atoms and Molecules</span></dd>
</dl>
<h2>Mentoring</h2>
<p>I’ve mentored or co-mentored 17 junior researchers on individual projects, including 12 at the University of Maryland. The other projects involved researchers at MIT, Peking University, Sun Yat-sen University and CSIC in Spain.</p>
<h2>Selected academic service</h2>
<dl class="service">
<dt>Grant review</dt><dd>Austrian Science Fund (FWF), <i>Principal Investigator Projects</i> (2025)</dd>
<dt>Conference referee</dt><dd>QIP 2027 and QCTiP 2025</dd>
<dt>Journal referee</dt><dd><i>Physical Review X</i>, <i>Physical Review Letters</i>, <i>PRX Quantum</i> and <i>Quantum</i></dd>
<dt>Co-organizer</dt><dd>RQS Summer School (2026) and JQI–QuICS–CMTC Friday Quantum Seminar (2025–26)</dd>
<dt>Discussion leader</dt><dd>Gordon Research Seminar on Quantum Science (2026)</dd>
<dt>Session chair</dt><dd>APS Global Physics Summit (2025, 2026)</dd>
</dl>
<h2>Selected honors</h2>
<dl>
<dt>2026</dt><dd>Our team received the {link(award_url, "University of Maryland Invention of the Year Award (quantum category)")} for TOPAI, a photonic architecture for optical computing and AI.</dd>
<dt>2019</dt><dd>Selected as a young scientist for the 69th Lindau Nobel Laureate Meeting.</dd>
</dl>
</div>'''


def research():
    sections = []
    for group in groups:
        topics = []
        for topic in group.get("subtopics", []):
            legacy = topic.get("legacy_ids", {})
            entries = ''.join(
                (f'<span id="{escape(legacy[key])}"></span>' if key in legacy else '') + research_paper(key)
                for key in topic["papers"]
            )
            topics.append(f'''<section class="subtopic" id="{topic["id"]}"><h3>{escape(topic["title"])}</h3>
{entries}</section>''')
        if not topics:
            topics = [research_paper(key) for key, story in stories.items() if story["group"] == group["id"]]
        if group["id"] == "measure":
            sections.append('<span id="noise"></span>')
        intro = f'<p class="theme-intro">{escape(group["intro"])}</p>' if "intro" in group else ""
        sections.append(f'<section class="group research-theme" data-theme="{group["id"]}" id="{group["id"]}"><h2>{step_label(group)}{escape(group["title"])}</h2>{intro}{"".join(topics)}</section>')
    return f'<script defer src="../research.js"></script><h1>Research</h1><p class="research-intro">I organize my research around the quantum simulation workflow. {WORKFLOW_DESCRIPTION}</p><p>My publication list is on {link(scholar, "Google Scholar")}. You can also browse {link("../publications/index.html", "publications by year")}.</p>{research_directory()}{AUTHOR_KEY}'  + ''.join(sections)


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
{link(p["url"],p["title"])}{citation(p, "../research/index.html")}<small>{companion}</small>{results_and_figures(key)}</div></article>''')
        rows.append('</section>')
    return ''.join(rows)


def page(slug, title, body):
    base = "../" if slug else ""
    nav = []
    for key in ["", "research", "activities"]:
        active = ' aria-current="page"' if key == slug else ""
        href = f"{base}{key}/index.html" if key else f"{base}index.html"
        nav.append(f'<a href="{href}"{active}>{key.title() or "Home"}</a>')
    nav.append(link(base+"cv.pdf","CV (PDF)"))
    # Every page shares the same header: name on the left, navigation on the right.
    brand = link(base+"index.html", "Zhi-Yuan Wei", "brand")
    desc = "Zhi-Yuan (Julian) Wei’s research on quantum simulation, from state preparation and quantum dynamics to measurement, noise, and inference from data."
    page_title = f"{title} · Zhi-Yuan Wei" if slug else f"Zhi-Yuan Wei · {title}"
    html = f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{escape(page_title)}</title><meta name="description" content="{desc}"><link rel="stylesheet" href="{base}style.css"></head>
<body><a class="skip" href="#main">Skip to content</a><header><div class="bar">{brand}<nav aria-label="Main navigation">{''.join(nav)}</nav></div></header>
<main id="main" class="{'inner' if slug else 'home'}">{body}</main><footer><span>Zhi-Yuan (Julian) Wei · University of Maryland</span><div>{link(email,"Email")}{link(scholar,"Google Scholar")}</div></footer></body></html>'''
    target = OUT / slug
    target.mkdir(parents=True,exist_ok=True)
    (target / "index.html").write_text(html)


def build():
    shutil.copytree(ROOT / "public", OUT, dirs_exist_ok=True)
    page("", "Quantum simulation", homepage())
    page("research", "Research", research())
    page("activities", "Academic activities", activities())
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
