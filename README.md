# Natalie Kupperman: personal site

Three static pages, no build step:

- `index.html`: home page (neutral personal brand)
- `research.html`: Kupperman Research Group (Riso style)
- `advisory.html`: Kupperman Advisory
- `files/Kupperman_CV.pdf`: CV, linked from the home and Research Group pages. To update it, replace this file with a new one of the same name.

HOOS Lab is not hosted here. It has its own repo (HOOS-Lab/HOOS-Lab.github.io, live at https://hoos-lab.github.io/), and every page links out to it.

## Before going live: fill in placeholders

Search all three files for these and replace them:

| Placeholder | Replace with |
|---|---|

## Deploy on GitHub Pages

1. Create a new repository on your GitHub account (n-kupperman) named exactly `n-kupperman.github.io`. The site will then live at `https://n-kupperman.github.io`, which is the address already set in `_tools/site.json`. (If you name the repo anything else, the address becomes `https://n-kupperman.github.io/<repo-name>/`; update `_tools/site.json` to match and run the build.)
2. Upload these files to the root of the repo (Add file → Upload files), then commit.
3. Go to Settings → Pages. Under "Build and deployment", choose "Deploy from a branch", set the branch to `main` and the folder to `/ (root)`, then save.
4. The site goes live within a minute or two at the address shown on that page.

Optional custom domain: add it under Settings → Pages → Custom domain, then point your DNS at GitHub Pages as GitHub's instructions describe.

## Paper pages, Markdown copies and AI discovery

- `publications.html` lists every paper; each one has its own page in `papers/` with a summary, DOI, citation and BibTeX, plus Google Scholar citation tags and schema.org data.
- Every page has a Markdown copy next to it (`index.md`, `research.md`, `papers/….md`, etc.) so AI tools can read and cite it. `llms.txt` lists them all; `sitemap.xml` and `robots.txt` help search engines.
- These files are generated. To add or change a paper, edit `_tools/papers.json`, then run `python3 _tools/build.py` from the repo root.
- The site address is set in `_tools/site.json` (`https://n-kupperman.github.io`). If you add a custom domain later, change it there and rerun the build.
