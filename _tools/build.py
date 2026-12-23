#!/usr/bin/env python3
"""Generate the paper pages, publications index, Markdown copies, llms.txt and sitemap.

Run from the repository root:  python3 _tools/build.py
Edit _tools/papers.json to add or change a paper, and _tools/site.json for the site address.
"""
import json, html, os, re, datetime

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = json.load(open(os.path.join(ROOT, "_tools", "site.json")))
BASE = SITE["base_url"].rstrip("/")
PAPERS = json.load(open(os.path.join(ROOT, "_tools", "papers.json")))
ME = ("Kupperman N", "Kramer N", "Kramer NA")
NAME = "Natalie Kupperman"
TODAY = datetime.date.today().isoformat()

TYPE_ORDER = ["Journal article", "Systematic review", "Case report", "Editorial", "Preprint"]
SECTION = {"Journal article": "Peer-reviewed journal articles", "Systematic review": "Peer-reviewed journal articles",
           "Case report": "Peer-reviewed journal articles", "Editorial": "Editorials and commentaries",
           "Preprint": "Preprints"}
SECTIONS = ["Peer-reviewed journal articles", "Editorials and commentaries", "Preprints"]

e = html.escape


def author_html(a):
    return f"<b>{e(a)}</b>" if a in ME else e(a)


def full_name(a):
    """'Kupperman N' -> 'Kupperman, N' for citation meta tags."""
    if " " not in a or a.startswith("ARROW"):
        return a
    last, init = a.rsplit(" ", 1)
    return f"{last}, {init}"


def citation_text(p):
    vol = f" {p['volume']}" if p["volume"] else ""
    iss = f"({p['issue']})" if p["issue"] else ""
    pg = f":{p['pages']}" if p["pages"] else ""
    venue = f"{p['journal']}. {p['year']};{vol.strip()}{iss}{pg}." if p["volume"] else f"{p['journal']}. {p['year']}."
    return f"{', '.join(p['authors'])}. {p['title']}. {venue} doi:{p['doi']}"


def bibtex(p):
    key = re.sub(r"[^a-z0-9]", "", p["authors"][0].split()[0].lower()) + str(p["year"]) + re.sub(r"[^a-z]", "", p["title"].split()[0].lower())
    kind = "misc" if p["type"] == "Preprint" else "article"
    lines = [f"@{kind}{{{key},", f"  title   = {{{p['title']}}},",
             f"  author  = {{{' and '.join(full_name(a) for a in p['authors'])}}},"]
    lines.append(f"  journal = {{{p['journal']}}}," if kind == "article" else f"  howpublished = {{{p['journal']}}},")
    lines.append(f"  year    = {{{p['year']}}},")
    if p["volume"]: lines.append(f"  volume  = {{{p['volume']}}},")
    if p["issue"]: lines.append(f"  number  = {{{p['issue']}}},")
    if p["pages"]: lines.append(f"  pages   = {{{p['pages']}}},")
    lines.append(f"  doi     = {{{p['doi']}}}")
    lines.append("}")
    return "\n".join(lines)


def role_note(p):
    notes = []
    if p.get("arrow"):
        notes.append("ARROW consortium publication. Natalie Kupperman's role as ARROW Technical Director: data curation, software, methodology, and writing (review and editing).")
    if p.get("former_name"):
        notes.append("Published under Natalie Kupperman's former name, Kramer N.")
    return notes


# ---------- shared page chrome (Research Group Riso style) ----------
HEAD_FONTS = ('<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>'
              '<link href="https://fonts.googleapis.com/css2?family=Schibsted+Grotesk:wght@400;500;600;700;800&family=JetBrains+Mono:wght@400;500&family=Bagel+Fat+One&family=Space+Grotesk:wght@400;500;700&display=swap" rel="stylesheet">')

CSS = """*{box-sizing:border-box;min-width:0}
body{margin:0;background:#F6F3EC;color:#1A2340;font-family:'Space Grotesk',sans-serif;overflow-x:clip}
a{color:#232D4B}a:hover{color:#C25E00}
.bar{border-bottom:1px solid rgba(35,45,75,.25);font-family:'Schibsted Grotesk',sans-serif}
.bar nav{max-width:1376px;margin:0 auto;padding:18px 32px;display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px 24px}
.bar .name{font-size:18px;font-weight:700;letter-spacing:-.01em;text-decoration:none;color:#15181E}
.bar .links{display:flex;flex-wrap:wrap;gap:4px 22px;font-size:15px;font-weight:500}
.bar .links a{text-decoration:none;color:#15181E;padding:6px 0;border-bottom:2px solid transparent}
.bar .links a.on,.bar .links a:hover{border-bottom-color:#15181E}
main{max-width:980px;margin:0 auto;padding:48px 32px 72px}
.crumb{font-size:15px;font-weight:700}
.kicker{font-family:'JetBrains Mono',monospace;font-size:13px;letter-spacing:.04em;color:#4A5160;margin-top:28px}
h1{margin:12px 0 18px;font-size:clamp(28px,3.6vw,44px);font-weight:700;line-height:1.12;letter-spacing:-.01em}
.authors{font-size:17px;line-height:1.6;margin:0}
.venue{font-size:17px;margin:8px 0 0}
.note{font-size:14px;color:#4A5160;margin:10px 0 0;line-height:1.5}
.actions{display:flex;flex-wrap:wrap;gap:12px 20px;align-items:center;margin:26px 0 8px}
.pill{font-weight:700;font-size:16px;color:#1A2340;background:#E57200;padding:12px 22px;border-radius:999px;text-decoration:none}
.pill:hover{color:#1A2340;background:#F08A2A}
h2{font-size:22px;margin:44px 0 12px;padding-top:18px;border-top:3px dashed #232D4B}
.summary{font-size:19px;line-height:1.6;margin:0;max-width:720px}
.tags{display:flex;flex-wrap:wrap;gap:8px;margin:0;padding:0;list-style:none}
.tags li{font-size:14px;border:1px solid rgba(35,45,75,.4);border-radius:999px;padding:4px 12px}
pre{background:#fff;border:1px solid rgba(35,45,75,.2);padding:14px 16px;overflow-x:auto;font-family:'JetBrains Mono',monospace;font-size:13px;line-height:1.5;white-space:pre-wrap;overflow-wrap:anywhere}
.cite{font-size:15px;line-height:1.6;background:#fff;border:1px solid rgba(35,45,75,.2);padding:14px 16px;margin:0}
.list{list-style:none;padding:0;margin:0}
.list li{padding:18px 0;border-top:1px solid rgba(35,45,75,.25)}
.list li:last-child{border-bottom:1px solid rgba(35,45,75,.25)}
.list .t{font-size:18px;font-weight:700;line-height:1.35;text-decoration:none}
.list .t:hover{text-decoration:underline}
.list .m{font-size:15px;margin-top:6px;color:#3A4150}
.yr{font-family:'JetBrains Mono',monospace;font-size:13px;color:#4A5160}
footer{max-width:980px;margin:0 auto;padding:18px 32px 56px;border-top:3px dashed #232D4B;display:flex;flex-wrap:wrap;justify-content:space-between;gap:12px;font-size:14px}
.bar .name{padding:10px 0;display:inline-block}
.bar .links a{padding:10px 0}
.crumb{display:inline-block;padding:10px 0}
.actions span a,footer a{display:inline-block;padding:8px 0}
.list .t{display:inline-block;padding:4px 0}
@media (max-width:600px){main{padding:32px 20px 56px}.bar nav{padding:18px 20px}footer{padding:18px 20px 48px}}"""


def nav(prefix, current=""):
    on = lambda k: ' class="on" aria-current="page"' if k == current else ""
    return (f'<header class="bar"><nav aria-label="Site"><a class="name" href="{prefix}index.html">Natalie Kupperman, PhD, ATC</a>'
            f'<div class="links"><a href="https://hoos-lab.github.io/">HOOS Lab ↗︎</a><a href="{prefix}research.html"{on("research")}>Research Group</a>'
            f'<a href="{prefix}publications.html"{on("pubs")}>Publications</a><a href="{prefix}advisory.html">Consulting</a></div></nav></header>')


def foot(prefix, md_href):
    return (f'<footer><span>Natalie Kupperman, PhD, ATC · School of Data Science, University of Virginia · '
            f'<a href="mailto:kupperman@virginia.edu">kupperman@virginia.edu</a></span>'
            f'<span><a href="{md_href}">Markdown version</a> · <a href="{prefix}llms.txt">llms.txt</a></span></footer>')


def paper_html(p):
    url = f"{BASE}/papers/{p['slug']}.html"
    md = f"{p['slug']}.md"
    desc = p["summary"].split(". ")[0].rstrip(".") + "."
    meta = [f'<meta name="citation_title" content="{e(p["title"])}">']
    meta += [f'<meta name="citation_author" content="{e(full_name(a))}">' for a in p["authors"]]
    meta.append(f'<meta name="citation_publication_date" content="{p["date"].replace("-", "/") if p.get("date") else p["year"]}">')
    meta.append(f'<meta name="citation_{"journal_title" if p["type"] != "Preprint" else "publisher"}" content="{e(p["journal"])}">')
    if p["volume"]: meta.append(f'<meta name="citation_volume" content="{e(p["volume"])}">')
    if p["issue"]: meta.append(f'<meta name="citation_issue" content="{e(p["issue"])}">')
    if p["pages"]:
        fp, _, lp = p["pages"].partition("-")
        meta.append(f'<meta name="citation_firstpage" content="{e(fp)}">')
        if lp: meta.append(f'<meta name="citation_lastpage" content="{e(lp)}">')
    meta.append(f'<meta name="citation_doi" content="{e(p["doi"])}">')
    meta.append(f'<meta name="citation_abstract_html_url" content="{e(url)}">')
    ld = {"@context": "https://schema.org", "@type": "ScholarlyArticle", "headline": p["title"], "name": p["title"],
          "author": [{"@type": "Person", "name": NAME, "identifier": "https://orcid.org/0000-0002-4156-0114"} if a in ME else {"@type": "Person", "name": a} for a in p["authors"]],
          "datePublished": p.get("date") or str(p["year"]),
          "isPartOf": {"@type": "Periodical", "name": p["journal"]},
          "identifier": {"@type": "PropertyValue", "propertyID": "DOI", "value": p["doi"]},
          "sameAs": f"https://doi.org/{p['doi']}", "url": url, "abstract": p["summary"],
          "keywords": ", ".join(p["keywords"]), "genre": p["type"]}
    notes = "".join(f'<p class="note">{e(n)}</p>' for n in role_note(p))
    vol = (f", {e(p['volume'])}" + (f"({e(p['issue'])})" if p["issue"] else "") + (f", {e(p['pages'])}" if p["pages"] else "")) if p["volume"] else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{e(p['title'])} | Natalie Kupperman</title>
<meta name="description" content="{e(desc)}">
<link rel="canonical" href="{e(url)}">
<link rel="alternate" type="text/markdown" href="{md}" title="Markdown version">
<link rel="icon" type="image/png" sizes="32x32" href="../files/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="../files/favicon-16.png">
<link rel="apple-touch-icon" href="../files/favicon-180.png">
{chr(10).join(meta)}
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{HEAD_FONTS}
<style>{CSS}</style>
</head>
<body>
{nav('../', 'pubs')}
<main>
<a class="crumb" href="../publications.html">← All publications</a>
<div class="kicker">{e(p['type'].upper())} · {p['year']}</div>
<h1>{e(p['title'])}</h1>
<p class="authors">{', '.join(author_html(a) for a in p['authors'])}</p>
<p class="venue"><i>{e(p['journal'])}</i> · {p['year']}{vol}</p>
{notes}
<div class="actions"><a class="pill" href="https://doi.org/{e(p['doi'])}">Read the paper ↗︎</a><span>DOI: <a href="https://doi.org/{e(p['doi'])}">{e(p['doi'])}</a></span></div>
<h2>Summary</h2>
<p class="summary">{e(p['summary'])}</p>
<h2>Topics</h2>
<ul class="tags">{''.join(f'<li>{e(k)}</li>' for k in p['keywords'])}</ul>
<h2>How to cite</h2>
<p class="cite">{e(citation_text(p))}</p>
<h2>BibTeX</h2>
<pre>{e(bibtex(p))}</pre>
</main>
{foot('../', md)}
</body>
</html>
"""


def paper_md(p):
    lines = [f"# {p['title']}", "",
             f"- **Authors:** {', '.join(p['authors'])}",
             f"- **Published in:** {p['journal']}, {p['year']}" + (f", {p['volume']}" + (f"({p['issue']})" if p['issue'] else "") + (f", {p['pages']}" if p['pages'] else "") if p['volume'] else ""),
             f"- **Type:** {p['type']}",
             f"- **DOI:** [{p['doi']}](https://doi.org/{p['doi']})",
             f"- **Page:** {BASE}/papers/{p['slug']}.html"]
    lines += [f"- **Note:** {n}" for n in role_note(p)]
    lines += ["", "## Summary", "", p["summary"], "", "## Topics", "", ", ".join(p["keywords"]), "",
              "## How to cite", "", citation_text(p), "", "## BibTeX", "", "```bibtex", bibtex(p), "```", ""]
    return "\n".join(lines)


def sorted_papers():
    return sorted(PAPERS, key=lambda p: (p.get("date") or str(p["year"])), reverse=True)


def pubs_html():
    blocks = []
    for sec in SECTIONS:
        items = [p for p in sorted_papers() if SECTION[p["type"]] == sec]
        lis = "".join(
            f'<li><span class="yr">{p["year"]}</span><br><a class="t" href="papers/{p["slug"]}.html">{e(p["title"])}</a>'
            f'<div class="m">{", ".join(author_html(a) for a in p["authors"][:6])}{", et al." if len(p["authors"]) > 6 else ""} · <i>{e(p["journal"])}</i></div></li>'
            for p in items)
        blocks.append(f'<h2>{e(sec)}</h2><ul class="list">{lis}</ul>')
    ld = {"@context": "https://schema.org", "@type": "CollectionPage", "name": "Publications by Natalie Kupperman",
          "url": f"{BASE}/publications.html", "about": {"@type": "Person", "name": NAME, "sameAs": ["https://orcid.org/0000-0002-4156-0114", "https://scholar.google.com/citations?user=D5kM8gUAAAAJ", "https://datascience.virginia.edu/people/natalie-kupperman", "https://www.linkedin.com/in/natalie-kupperman/", "https://github.com/n-kupperman"]},
          "hasPart": [{"@type": "ScholarlyArticle", "name": p["title"], "url": f"{BASE}/papers/{p['slug']}.html",
                       "sameAs": f"https://doi.org/{p['doi']}"} for p in sorted_papers()]}
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Publications | Natalie Kupperman</title>
<meta name="description" content="Peer-reviewed papers, editorials and preprints by Natalie Kupperman, PhD, ATC, on athlete monitoring, injury and return to sport, ACL reconstruction outcomes, and AI in sports medicine.">
<link rel="canonical" href="{BASE}/publications.html">
<link rel="alternate" type="text/markdown" href="publications.md" title="Markdown version">
<link rel="icon" type="image/png" sizes="32x32" href="files/favicon-32.png">
<link rel="icon" type="image/png" sizes="16x16" href="files/favicon-16.png">
<link rel="apple-touch-icon" href="files/favicon-180.png">
<script type="application/ld+json">{json.dumps(ld, ensure_ascii=False)}</script>
{HEAD_FONTS}
<style>{CSS}</style>
</head>
<body>
{nav('', 'pubs')}
<main>
<div class="kicker">KUPPERMAN RESEARCH GROUP</div>
<h1>Publications</h1>
<p class="summary">Each paper has its own page with a plain-language summary, the DOI and ready-to-use citations. Natalie Kupperman's name is in bold; papers before 2018 appear under her former name, Kramer N. The <a href="files/Kupperman_CV.pdf">CV</a> also lists conference abstracts and manuscripts under review.</p>
{''.join(blocks)}
</main>
{foot('', 'publications.md')}
</body>
</html>
"""


def pubs_md():
    out = ["# Publications: Natalie Kupperman, PhD, ATC", "",
           "Assistant Professor, School of Data Science, University of Virginia. ORCID: [0000-0002-4156-0114](https://orcid.org/0000-0002-4156-0114).",
           "Papers before 2018 appear under the former name Kramer N.", ""]
    for sec in SECTIONS:
        out += [f"## {sec}", ""]
        for p in [p for p in sorted_papers() if SECTION[p["type"]] == sec]:
            out.append(f"- **{p['title']}** ({p['year']}). {p['journal']}. DOI: [{p['doi']}](https://doi.org/{p['doi']}). "
                       f"Summary page: [{p['slug']}.md](papers/{p['slug']}.md)")
        out.append("")
    return "\n".join(out)


PAGES_MD = {
"index.md": """# Natalie Kupperman, PhD, ATC

Assistant Professor (tenure-track), School of Data Science, University of Virginia.
Contact: kupperman@virginia.edu · ORCID: [0000-0002-4156-0114](https://orcid.org/0000-0002-4156-0114) · [UVA profile](https://datascience.virginia.edu/people/natalie-kupperman) · [Google Scholar](https://scholar.google.com/citations?user=D5kM8gUAAAAJ&hl=en) · [LinkedIn](https://www.linkedin.com/in/natalie-kupperman/) · [GitHub](https://github.com/n-kupperman) · [CV (PDF)](files/Kupperman_CV.pdf)

I explore how people perform, get hurt, recover and return, and how data and AI can make those decisions better. My work happens in two places: a sports analytics and sports science lab, and a sports science and biomedical research group.

## 01 · HOOS Lab
Health, Outcomes & Optimization in Sport. On-field and on-court analytics, athlete performance, and ticketing and development analytics for UVA Athletics and other teams, built for staff, coaches and athletes. Site: https://hoos-lab.github.io/

## 02 · Kupperman Research Group
Translational research that brings data science and AI methods into sports science, sports medicine, orthopaedics and biomedical research, from new methods to tools clinicians actually use. Part of UVA's Center for Human Motion and Performance (CHAMP). Page: [research.md](research.md)

## Also
- **Teaching & mentoring:** Design, communication and programming courses in the School of Data Science, and a new sports data science practicum. Advisor to PhD, master's and undergraduate researchers, and faculty advisor to the Sports Analytics Club at UVA.
- **Service & reviewing:** Chair, SDS Faculty Council. Technical Director, ARROW. NIH Early Career Reviewer. Incoming member, UVA Athletics Advisory Council. Former chair, SDS Design Curriculum Work Group.
- **Talks & writing:** Invited talks at the MIT Sloan Sports Analytics Conference, the Carnegie Mellon Sports Analytics Conference and the Smithsonian's Lemelson Center. Recent writing in British Journal of Sports Medicine and Medicine & Science in Sports & Exercise.

## Consulting: Kupperman Advisory
Independent consulting in sports data and wearables, AI and analytics, research and evaluation, and policy and governance. Contact: kupperman.advisory@gmail.com. Page: [advisory.md](advisory.md)

Publications: [publications.md](publications.md)

This is a personal website. Kupperman Advisory is an independent business and is not affiliated with or endorsed by the University of Virginia.
""",
"research.md": """# Kupperman Research Group: getting good evidence into practice

Also referred to as the Kupperman Lab. HOOS Lab is its sports-focused partner lab.

School of Data Science, University of Virginia · part of UVA's Center for Human Motion and Performance (CHAMP). Led by Natalie Kupperman, PhD, ATC (kupperman@virginia.edu).

We study how people get hurt, recover and return to activity, how proven care does (or doesn't) reach the people it's meant for, and how data, wearables and AI can help without becoming black boxes.

## Research areas
1. **Injury, recovery & return.** What predicts injury, what recovery really looks like over time, and how clinicians and staff decide when someone is ready to go back.
2. **Implementation, in real settings.** Why proven care and good tools often don't get used in clinics and athletic programs, and which strategies actually change that.
3. **AI & wearables that show their work.** Explainable models, wearable data and AI tools, built and tested with the clinicians, coaches and patients who will rely on them.

## Current projects
- **ARROW & DART.** As Technical Director of the ACL Reconstruction and Rehabilitation Outcomes Workgroup (ARROW), a 9-site clinical registry, Natalie Kupperman builds its data infrastructure, [DART](https://acldashboard.com) (a clinician-facing dashboard), and researcher tools for using the data as a comparison cohort.
- **AI in sports medicine.** A review of where AI is helping in sports medicine, where it falls short, and the principles for using it responsibly.
- **Can we trust LLM advice?** How large language models handle contested sports-science evidence, and what that means for the practitioners who ask them.

## Featured paper
[Artificial intelligence is not a useful tool in exercise science and sports medicine](papers/2026-hando-ai-not-useful-mse.md). Hando BR, Kupperman N, Brown DE, Angadi SS. Medicine & Science in Sports & Exercise, 2026. DOI: [10.1249/MSS.0000000000004045](https://doi.org/10.1249/MSS.0000000000004045)

All publications: [publications.md](publications.md)

## Join
We work with PhD students, postdocs, MSDS students and clinical and practitioner collaborators who care about getting evidence into practice. Contact kupperman@virginia.edu.
""",
"advisory.md": """# Kupperman Advisory

Independent advice for teams and companies working with athlete and biometric data. Sports data and analytics, AI and wearables, research and evaluation, and policy and data governance, from someone who builds and tests these methods for a living.

- **For:** athletic departments, teams, sports-tech and health-tech companies, research groups
- **Format:** advisory retainers, scoped projects, workshops
- **Contact:** kupperman.advisory@gmail.com

## Services
- **A · Sports data & analytics.** Turn athlete monitoring data into decisions staff trust: what to track, how to model it, and how to show it. Typical work: monitoring audits, dashboard design, injury-risk analysis, staff training.
- **B · AI & wearables.** Independent review of how health and sport AI products are built, validated and explained to users. Typical work: model and validation review, study design for product claims, explainability.
- **C · Policy & data governance.** Policies for collecting, using and protecting athlete data, wearables and AI tools, written so staff can follow them and athletes can trust them. Typical work: athlete data privacy and consent policies, wearable technology policies, AI use and vendor-review guidelines.
- **D · Research & evaluation.** Design and evaluate studies and programs, including whether a tool is actually adopted and used. Typical work: study design, implementation evaluation (RE-AIM, CFIR), analysis plans, grant support.

## Ways to work together
1. **Advisory retainer.** A standing monthly arrangement: an expert on call for your staff, regular check-ins, and quick reviews of data questions, vendor claims, new technology and policy as they come up. Best for athletic departments and companies that want ongoing judgment, not a single deliverable.
2. **Scoped projects.** A defined piece of work with a clear question, timeline and deliverables, such as a monitoring audit, a validation review or a policy draft. Projects often lead into a retainer.
3. **Workshops & training.** Sessions for coaches, sports medicine and performance staff, or product teams on using athlete data, wearables and AI well.

Every engagement starts with a 30-minute call about the problem, the data and the decisions it should inform.

Kupperman Advisory LLC · Charlottesville, VA. Independent of, and not endorsed by, the University of Virginia.
""",
}


def llms_txt():
    out = ["# Natalie Kupperman, PhD, ATC", "",
           "> Assistant Professor of Data Science at the University of Virginia. Research on athlete injury and return to sport, athlete monitoring and wearables, ACL reconstruction outcomes (ARROW registry), implementation science, and the validation of AI in sports medicine.", "",
           "Every page on this site has a Markdown copy at the same address ending in .md. Please cite papers by their DOI.", "",
           "## Pages", "",
           f"- [Home]({BASE}/index.md): overview of HOOS Lab, Kupperman Research Group and Kupperman Advisory",
           f"- [Kupperman Research Group]({BASE}/research.md): research areas, current projects, joining the group",
           f"- [Kupperman Advisory]({BASE}/advisory.md): independent consulting services",
           f"- [Publications]({BASE}/publications.md): all papers with links to summary pages",
           f"- [CV]({BASE}/files/Kupperman_CV.pdf): full curriculum vitae (PDF)", "",
           "## Papers", ""]
    for p in sorted_papers():
        out.append(f"- [{p['title']}]({BASE}/papers/{p['slug']}.md): {p['journal']}, {p['year']}. DOI {p['doi']}")
    return "\n".join(out) + "\n"


def sitemap():
    urls = ["index.html", "research.html", "advisory.html", "publications.html"] + [f"papers/{p['slug']}.html" for p in PAPERS]
    body = "".join(f"<url><loc>{BASE}/{u}</loc><lastmod>{TODAY}</lastmod></url>" for u in urls)
    return f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{body}</urlset>\n'


def main():
    os.makedirs(os.path.join(ROOT, "papers"), exist_ok=True)
    w = lambda rel, s: open(os.path.join(ROOT, rel), "w", encoding="utf-8").write(s)
    for p in PAPERS:
        w(f"papers/{p['slug']}.html", paper_html(p))
        w(f"papers/{p['slug']}.md", paper_md(p))
    w("publications.html", pubs_html())
    w("publications.md", pubs_md())
    for name, text in PAGES_MD.items():
        w(name, text)
    w("llms.txt", llms_txt())
    w("sitemap.xml", sitemap())
    w("robots.txt", f"User-agent: *\nAllow: /\n\nSitemap: {BASE}/sitemap.xml\n")
    print(f"Built {len(PAPERS)} paper pages, publications, Markdown copies, llms.txt, sitemap.xml, robots.txt")


if __name__ == "__main__":
    main()
