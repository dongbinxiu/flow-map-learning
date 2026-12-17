# Flow Map Learning

**Flow Map Learning — Theory, Algorithms, and Applications**

[Website](https://dongbinxiu.github.io/flow-map-learning/) · [Tutorial](https://dongbinxiu.github.io/flow-map-learning/tutorial.html) · [Publications](https://dongbinxiu.github.io/flow-map-learning/publications.html) · [Benchmarks](https://dongbinxiu.github.io/flow-map-learning/benchmarks.html) · [Related work](https://dongbinxiu.github.io/flow-map-learning/related.html)

This repository contains the Quarto source for the Flow Map Learning research website of Dongbin Xiu and collaborators. Start with the worked delay-closure tutorial, explore the Lorenz trajectory, or download the [notebook](downloads/FML_Delay_Tutorial.ipynb) to reproduce the two-sample predictor.

## Publish on GitHub Pages

Keep the publishing source set to **Settings → Pages → Build and deployment → Source → GitHub Actions**. The [workflow](.github/workflows/pages.yml) builds and tests pull requests. After a successful build on `main`, it deploys only the rendered website. Check [the workflow runs](https://github.com/dongbinxiu/flow-map-learning/actions/workflows/pages.yml) for deployment status. To rebuild the current version, select **Run workflow** on `main`.

Only public materials belong in this repository. Files in branches and pull requests are publicly visible even before deployment.

Keep the original Google Sites address in place. After checking the live site, add a prominent link on the original page so existing bookmarks and citations keep working.

## Update publications

Edit `content/papers.bib` for Xiu-coauthored papers. Start with a nearby entry, assign a unique, permanent BibTeX identifier and fill in the journal DOI, preprint identifier or both. Include a short original `annote`, `keywords` and a `section`. Supported sections are Foundations, Memory and closure, Deterministic FML, PDEs, Stochastic FML, Software, and Applications.

- Keep one entry through the transition from preprint to publication. Retain the preprint and stable key. Set the main URL to the journal DOI after publication.
- The journal year follows the issue. An optional `onlineyear` controls display order and filtering where the two dates differ. Within each year place newest additions first. The homepage shows the first three entries after sorting.
- Add a `code` link to an external code release as available. The resources field on the benchmark paper links to the local benchmark page.
- Change `updated` in `content/settings.json` when the bibliography changes. The website generates the individual and complete BibTeX files. Never edit those exports by hand.
- The current catalogue is a working selection. Check new publications, updated journal details, code availability and archive access periodically. Searches for author names and citations are important because some earlier articles do not include “flow map learning” in their titles.

## Editorial workflow

Dongbin Xiu personally decides on all outside listings and their wording. Keep all candidates, submissions, review notes and correspondence outside GitHub. Do not use public issues, discussions, branches or pull requests to take submissions. Do not harvest a live feed for display.

A private inbox or an editor-owned form can be connected by setting exactly one of the following in `content/settings.json`.

- `submission_form` accepts a Google Forms **responder** URL. Keep response summaries off. Do not share form edit links or response sheets. There is no connection from responses to publication.
- `submission_email` enables a browser-based email draft. This exposes the designated address publicly. Visitors must send the draft from their own mail client.
- Leave both fields empty to keep submissions closed. The site has no server-side database or file upload facility.

Only after the editor has approved the specific work and description, add a public record to `content/related.json`. The array entries have exactly five fields. Use the full title in `title`, a public HTTPS `url`, the approved short `description`, `approved_by` equal to Dongbin Xiu and `approved_on` in YYYY-MM-DD format. The page shows just the linked title and description. The approval fields are part of the public source. Validation checks the declaration and format only. Personal approval must be obtained separately.

## Local reproduction

Use Python 3.12 and Quarto 1.10.20. From the project root, with an optional virtual environment active, run

```sh
python -m pip install -r requirements.txt
python scripts/test_editorial.py
python scripts/build.py
```

The build prepares the included content before Quarto resolves it, then checks all local references, publication IDs, downloads, and the output file inventory. Open `_site/index.html` in a browser. For live editing, run `quarto preview` after the first build. Run the complete build again after changing metadata or Python code.

The notebook includes its outputs. To execute it, install NumPy 1.20 or later and Matplotlib 3.6 or later in a Jupyter environment. The tutorial uses an independent least-squares illustration of the first problem. The original experiments and archives are linked on the benchmark page. The interactive figure uses fourth-order Runge–Kutta integration of Lorenz 63 with a step of 0.005. Nine points sampled every 0.1 time units are highlighted in both views.

## Credits and maintenance

The research papers and software are linked to their original sources. The locally bundled Inter and Lora fonts retain the accompanying SIL Open Font License notices in `assets/fonts/`. See the [Quarto documentation](https://quarto.org/docs/publishing/github-pages.html), [GitHub Pages workflow guide](https://docs.github.com/en/pages/getting-started-with-github-pages/using-custom-workflows-with-github-pages) and [Google Forms sharing guide](https://support.google.com/docs/answer/2839588?hl=en).
