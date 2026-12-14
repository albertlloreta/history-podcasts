# History in Podcasts

History podcasts, lectures and documentaries in English, arranged in chronological order of the history they tell, plus a round-the-clock radio that plays them.

- Site: [history.allr.cat](https://history.allr.cat)
- Radio: [history.allr.cat/radio](https://history.allr.cat/radio/)

It is the English counterpart of [Història en pòdcasts](https://historia.allr.cat) ([code](https://github.com/albertlloreta/historia-podcasts)), in Catalan. A personal, non-profit educational project, not affiliated with or endorsed by any of the sources.

## How it works

Plain HTML, CSS and JavaScript, with no framework and no build step for the pages.

- `index.html`: the timeline, filters, map and player. It loads `list.json` first and `details.json` (descriptions and links) in the background.
- `search.js`: the search engine.
- `radio/index.html`: the radio. There is no streaming server: `radio/schedule.json` is a fixed list of episodes and durations, and each browser works out what is on from the time of day. Audio plays directly from each producer's own servers.
- `radio-oients/`: a small Cloudflare Worker with a Durable Object that counts how many people are listening.
- `legal.html`: legal notice and privacy.

Both pages also load a script that reports live visits to a separate private dashboard, which is not part of this repository. [`legal.html`](legal.html) says what it collects. Remove that `<script>` from the `<head>` of both pages if you reuse this code.

## Run it locally

```bash
node scripts/radio-schedule.mjs   # writes the radio's episode files to radio/f/
python3 -m http.server 8795       # http://localhost:8795
```

## Data

`episodes.json` is the full dataset. `scripts/build.py` generates it, along with `list.json` and `details.json`, from the raw podcast feeds and dates assigned by hand, which are not included here, so you can't run that script from this repository alone. `scripts/tags.py` adds topics, regions and places from keywords. Dates and tags are mostly automatic, done with the help of AI, and may contain mistakes.

`scripts/radio-durations.py` works out episode lengths, and `node scripts/radio-schedule.mjs --new` draws a new radio schedule.

## Deploy

`scripts/deploy.sh` copies what the site needs to `dist/` and publishes it to Cloudflare Workers. To publish your own copy, change the name and route in `wrangler.jsonc` first.

## Licence

The code is free software under the [GNU AGPL-3.0](LICENSE): you can use, study, modify and share it, as long as any derived version, including one offered as a website, is published under the same licence with its source code.

The licence does not cover episode titles, descriptions, cover art or recordings, which belong to their producers. The artworks behind the radio and the watercolour in the header (Préaulx, 1814, Rijksmuseum) are in the public domain or CC0; credits are in `radio/art/works.json`. Fonts are under the OFL and Apache 2.0.
