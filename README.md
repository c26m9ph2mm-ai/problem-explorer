# Balance — Problem Explorer

An interactive navigator for 37 sustainability & social innovation problem examples — each a real-world case study of how well-intentioned solutions create downstream unsustainabilities.

Companion to [sustainability-and-social-innovation.com/balance](https://sustainability-and-social-innovation.com/balance/).

## Features

- 37 illustrated problem cards, each with a case study, color-coded across 5 categories
- 65 illustrated solution cards, grouped by impact level, each with a sourced case study
- Balance Board: add problem cards, then attach solution cards to each (saved in the browser)
- Full-text search + category filter
- Deep-linkable cards (URL hash)
- Keyboard nav (← → Esc /)
- Pure HTML/CSS/JS — no build step

## Run locally

Open `index.html` in a browser, or:

```
python3 -m http.server 8765
```

## Embed

Once hosted on GitHub Pages, embed anywhere iframes are allowed:

```html
<iframe src="https://YOUR-USER.github.io/problem-explorer/" width="100%" height="800" frameborder="0"></iframe>
```

## Data

- `data.json` / `data.js`: problem cards and case studies. `CORRECTIONS.md` logs the December 2026 fact-check.
- `solutions.json` / `solutions.js`: solution cards.
- `cards/`: card artwork (`NN.webp` per problem, `solutions/<id>.webp` per solution).
