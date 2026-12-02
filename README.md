# PersonaLayer website

Source of the PersonaLayer project website. Plain HTML, CSS and JavaScript, with no build step, no frameworks and no requests to other sites (no web fonts, CDNs, analytics or embeds).

## Preview locally

```bash
python -m http.server 8770
```

Then open http://127.0.0.1:8770/. The pages also open directly from disk, except that `404.html` uses root-relative links (GitHub Pages serves it at any missing path, including nested ones).

## Structure

| Path | Content |
|---|---|
| `index.html` | What PersonaLayer is, the three parts, the study at a glance, the main finding, scope, authors and citation (with BibTeX) |
| `personas.html` | The 45 personas with search and category filters, and how the taxonomy was built |
| `study.html` | Research questions, design, measures, results, what they mean for practice, feasibility pilot, limitations and data availability |
| `tools.html` | PL_WebAssist and PL_WebEval: what they do, installation, privacy, output |
| `about.html` | People, citation (BibTeX with a copy button), publications, licence, contact, accessibility statement |
| `404.html` | Not-found page |
| `llms.txt` | Plain-text summary of the site for AI assistants and AI search ([llmstxt.org](https://llmstxt.org/) format): key facts, notes for accurate summaries, and links to the pages, data and code |
| `636838c9e798113dcb610d8ff8f09398.txt` | IndexNow key file, which lets the site notify Bing and other IndexNow search engines of changed pages |
| `assets/css/style.css` | All styles; colour tokens on `:root` with a dark-mode variant |
| `assets/js/main.js` | Progressive enhancements: mobile menu, persona filters, copy buttons, tab stops only on scroll areas that actually scroll |
| `assets/img/` | Figures (flattened onto white) and the Open Graph image. The model-ranking figure (`index.html`, `study.html`) and the persona-origins Venn diagram (`personas.html`) are drawn in HTML and inline SVG, not as images |
| `data/personas.json`, `data/categories.json` | Persona data shown on `personas.html` |
| `data/personas.csv` | Persona list for download (ID, name, category, description, recommended actions), written from `data/personas.json` in UTF-8 with a byte-order mark so that Excel shows the characters correctly |
| `scripts/render_personas.py` | Regenerates the persona list in `personas.html` from the JSON files |
| `scripts/build_venn_svg.py` | Prints the persona-origins Venn diagram (inline SVG in `personas.html`) from `data/personas.json` |
| `scripts/build_personas_csv.py` | Writes `data/personas.csv` from `data/personas.json` |

## Updating the personas

The persona list is static HTML, so it works without JavaScript; `main.js` only filters it. After editing `data/personas.json` or `data/categories.json`, run:

```bash
python scripts/render_personas.py
python scripts/build_personas_csv.py
```

If the persona sources change, also run `python scripts/build_venn_svg.py .` and paste its output into the figure in `personas.html`.

## Content rules

- To cite PersonaLayer, please use the [dissertation](https://hanyang.dcollection.net/srch/srchDetail/200001007231?localeParam=en) (Aksu, 2026). The Study page summarizes the design and results of the study, which are reported in full in Chapter 3 of the dissertation. Every number on the site must match that chapter. The BibTeX entry appears on the Home and About pages and in `llms.txt`; keep the three identical.
- The models' scores are self-assessments, not accessibility measurements, so report them as what each model said about its own work. The 10-person pilot was a feasibility check and supports no conclusion about differences between models.
- The benchmark results of all 270 scenarios are openly available in the `study_data` folder of the PL_WebEval repository; the anonymized expert ratings are available from the authors on reasonable request. Keep the data statements on the Study, Home and About pages consistent with this.
- Keep the site at WCAG 2.2 AA, with one `h1` per page, visible focus, 4.5:1 text contrast, keyboard operation and no horizontal scrolling at 320 px.

## Deployment

GitHub Pages serves this repository (PersonaLayer/PersonaLayer.github.io) at https://personalayer.org/. The `CNAME` file holds the custom domain, and https://personalayer.github.io/ and www.personalayer.org forward to it. The domain's DNS has four `A` and four `AAAA` records for GitHub Pages on the apex and a `CNAME` record from `www` to `personalayer.github.io`. The canonical, Open Graph, JSON-LD, sitemap and robots URLs use https://personalayer.org/, and the links in `404.html` are root-relative, so the site must be served from the root of a domain. `.nojekyll` turns off Jekyll processing. Working material such as drafts and QA reports is kept outside this folder, so copying or uploading the whole folder deploys only the site. `.gitignore` also excludes `_brief/`, `_drafts/` and `_qa/` in case such folders are created here again.

## Search engines

Every page has its own title, description, canonical URL and Open Graph tags. Structured data (JSON-LD) is in the `<head>` of three pages: `index.html` describes the website, the two tools, the authors (with their ORCID iDs) and the dissertation, and `personas.html` and `study.html` describe the persona list and the benchmark results as datasets for Google Dataset Search. Keep their wording and numbers in step with the page text and the data statements above. `sitemap.xml` lists the five pages; update its `lastmod` dates when pages change.

The site is verified in Google Search Console and Bing Webmaster Tools by the `google-site-verification` and `msvalidate.01` meta tags in the `<head>` of `index.html`. Keep both tags there, or the verification lapses.

`llms.txt` restates the main facts for AI assistants and AI search tools, so it follows the same rule: every statement and number must also be on the pages. `robots.txt` allows all crawlers, including AI crawlers such as GPTBot, OAI-SearchBot, ClaudeBot and PerplexityBot. After changing pages, notify Bing and the other IndexNow search engines by opening this address, with the changed page in `url`:

```
https://api.indexnow.org/indexnow?url=https://personalayer.org/study.html&key=636838c9e798113dcb610d8ff8f09398
```

## Licence

The PersonaLayer source code (PL_WebAssist, PL_WebEval) is released under the Apache License 2.0. Text and figures on this website are © 2025–2026 Emirhan Aksu. PersonaLayer was developed by Emirhan Aksu and Ali Mert Coygun.
