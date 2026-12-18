# SIESTA website

Website of the SIESTA collaboration (*Stellar evolution of Intermediate-mass stars with Exo-comets, discS, planeTs and Asteroids*), in English, Spanish and Italian.

**Status: draft.** The site is hidden from search engines and shows a "draft" banner. It is still reachable by anyone who has the link, so do not add personal data (photos, e-mails) until each person has agreed.

## How it works

All the text lives in a few YAML files. A small Python script turns them into plain HTML pages, and GitHub publishes them automatically.

| File | What it holds |
| --- | --- |
| `content/site.yml` | Shared data: members, institutions, publications, talks, contact e-mail, `draft` switch |
| `content/en.yml` | English texts |
| `content/es.yml` | Spanish texts |
| `content/it.yml` | Italian texts |
| `assets/img/team/` | Member photos (4:3, at least 800 × 600 px) |
| `assets/talks/` | Slide PDFs |
| `build.py` | Generates the site into `_site/` |

The three language files must have the same keys. `build.py` prints a warning when a translation is missing.

## Editing content (no installation needed)

1. Open the file on GitHub (for example `content/en.yml`) and click the pencil icon.
2. Change the text. Keep the indentation and the `key: value` layout.
3. Commit the change. GitHub rebuilds and republishes the site in about one minute (see the **Actions** tab).

Common tasks:

- **New publication:** add an entry at the top of `publications` in `content/site.yml`, then add its key result under `publications.results` in each language file.
- **Member photo:** upload the image to `assets/img/team/` and write its file name in the member's `photo` field in `content/site.yml`.
- **Member links:** fill in `email`, `orcid` (only the number) and `ads` (full link) in `content/site.yml`.
- **Talk venue, date or slides:** fill in `venue`, `date` and `slides` (PDF name in `assets/talks/`) in `content/site.yml`.
- **New member:** add them to `members` in `content/site.yml` and add their `topics` and `bio` under `team.members` in each language file.
- **New language:** copy `content/en.yml` to `content/<code>.yml`, translate it and add the code to `languages` in `content/site.yml`.

## Previewing on your computer

```bash
pip install pyyaml
python3 build.py --serve
```

Then open http://localhost:8000.

## Publishing on GitHub Pages (first time)

The site lives in the organisation [`siesta-stars-and-planets`](https://github.com/siesta-stars-and-planets).

1. In the organisation, create an empty **public** repository named `siesta-stars-and-planets.github.io` (no README, licence or .gitignore).
2. In the repository: **Settings → Pages → Build and deployment → Source: GitHub Actions**.
3. Push this folder: `git push -u origin main`.
4. After about a minute the site is at `https://siesta-stars-and-planets.github.io/`.
5. Add at least one more member of the consortium as owner of the organisation.

## When the site does not update

GitHub sends an e-mail "Publish site: Some jobs were not successful" when the build fails. The live site keeps the previous version until the error is fixed.

1. Open the **Actions** tab, click the failed run, then the **build** job, and expand the step **Run python build.py**. The last lines say what is wrong.
2. `ERROR: content/<file>.yml is not valid YAML near line N`: look at that line (or the one just above). Most often the indentation does not match the entries around it: every list item in `site.yml` starts with two spaces and a dash, `  - id: ...`.
3. `WARNING` lines do not stop the build, but tell you about a key missing in a translation, a key with a typo, or a photo or PDF that is not in `assets/`.
4. Fix the file, commit, and the site is rebuilt.

Tip: when adding a talk, publication or member, copy an existing entry and change its values; that keeps the indentation right. The `id` of a new talk must be written the same way in `site.yml` and under `talks.messages` in the three language files.

## Opening the site to the public

When the consortium agrees on a first version:

1. Set `draft: false` in `content/site.yml`.
2. Make sure every member has approved their photo and description.
3. Commit. The banner and the `noindex` tags disappear and search engines may index the site.
