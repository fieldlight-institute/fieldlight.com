# Fieldlight Institute / fieldlight.com

Source for [fieldlight.com](https://fieldlight.com), the public website and publication surface of Fieldlight Institute.

Fieldlight Institute develops public research, working systems, and institutional methods for human-owned AI infrastructure. The Institute is founded and led by writer and systems builder Anni McHenry.

## Public architecture

- `index.html` is the institutional front door.
- `writing/index.html` is the complete catalog of 64 public writing entries by Anni McHenry.
- `writing/*/index.html` contains the individual Fieldlight reading surfaces.
- `continuity/` maps evidence-backed connections across 63 registered reading surfaces, records an explicit public baseline, and provides device-local reader state.
- `writing/on/` publishes the five-part literary collage *On…*, preserving its source order, migrating refrain, and marginal rabbit motion.
- `institute/index.html` is the full six-part Fieldlight Institute surface.
- `institute/participant-charter/` publishes the Participant Charter.
- `institute/the-right-not-to-be-processed/` publishes the companion constitutional note for Charter 0.4, Right 20.
- `institute/governed-archive-acquisition/` publishes the working method for compensated, identity-blind, no-human-read archive research.
- `systems/index.html` is the public register of working Fieldlight systems.
- `story-worlds/` contains explicitly authored creative work and story-worlds.
- `engage/` gives institutions, teams, funders, and collaborators four concrete routes from public work to consequence.
- `stream/` is Anni’s chronological stream, with Everything and Publications views.
- `stream/feed.xml` and `stream/feed.json` deliver Everything, including complete short posts and photographs.
- `feed.xml` and `feed.json` remain the Publications subscription addresses.
- `post/` is Fieldlight's phone-and-Mac text-and-photo composer, with device-local drafts and a restricted connection to the author-owned GitHub repository.
- See [Stream publishing](docs/stream.md) for use, generation, deployment, and the [agent handoff](docs/stream.md#agent-handoff).
- `llms.txt` provides a machine-readable institutional and publication index.
- `sitemap.xml` lists indexable HTML pages.

Reader Continuity distinguishes publications from public source context. Private notebook material is never exposed by the continuity layer; only creator-authorized public source records may appear there.

Canonical Markdown for Anni McHenry's public writing remains in [`annimch04/public-writing`](https://github.com/annimch04/public-writing). Fieldlight Institute is the publisher of selected reading surfaces; it does not replace the author-owned source record.

## Measurement

Fieldlight uses Cloudflare Web Analytics for privacy-preserving aggregate site traffic and Google Search Console for Google Search visibility. Google Analytics is not installed.

See [`docs/measurement.md`](docs/measurement.md) for configuration and maintenance details.

## Site navigation

Mella belongs in the top navigation on every reader and author-tool page. Story Worlds remains available from Writing rather than occupying a main-menu slot. Bespoke article layouts retain their design but must include the Mella link in their header. Stream templates follow the same rule.

`python3 scripts/check-navigation.py` audits every publishable HTML page and the stream templates. Publication runs this check before packaging, so a missing Mella link or an old Story Worlds menu blocks deployment. The Google ownership-verification file is not a page and is excluded.


## Public site search

The small magnifier in every opening navigation opens the shared search panel.
Command/Ctrl+K also opens it; Escape closes it and returns focus. The separate
`/search/` page includes a complete linked directory that works without JavaScript.
No extra named navigation item is added. Queries remain in browser memory, never
in a URL, analytics event, local storage, or a model request. Existing page-view
analytics remain in place.

`assets/site-search.js` and `assets/site-search.css` own the approved shared UI.
`python3 scripts/build-search.py` generates `assets/search-index.json` and
`search/index.html` from the public sitemap and `scripts/templates/search.html`.
Only published main content is indexed; scripts, navigation, author tools,
private folders, untracked files, symlinks and noindex pages are excluded. The
index loads on first use, favors exact titles, and supports retry and additional
results. It does not connect to Mella or the private archive.

The Pages build regenerates search after stream publication and sitemap changes.
New page layouts must retain the opening `/search/` anchor and both search assets;
`check-navigation.py` enforces that on every page and template. Keep the search
asset version in that check aligned when changing asset URLs. Run Python tests,
`node --test tests/*.mjs`, and `python3 scripts/build-search.py --check` before
publication. Browser acceptance is recorded in `docs/search-release-20261213.json`.
