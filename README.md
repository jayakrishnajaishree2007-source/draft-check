# Draft check

One-page plagiarism checker, AI-writing checker and humaniser for papers.

- **Report:** checks every sentence against public web pages and links the sources. An optional second pass looks for reworded copying. Results are reused, so the same text gets the same score.
- **Paper search:** looks for exact 8-word phrases in [OpenAlex](https://openalex.org), which has searchable full text for about 72 million papers (about 650,000 of them IEEE, January 2027). A free OpenAlex key raises the daily limit.
- **AI writing:** flagged only when two readings agree. Short paragraphs are judged with their neighbours.
- **Compare with my files:** finds runs of 6+ matching words against your own PDFs, in the browser.
- **Humanise:** rewrites flagged parts, then checks for lost numbers, citations and changed meaning. Uploaded Word files keep their layout, images and tables.
- **IEEE:** similarity limits, numbered and author-year reference checks, AI disclosure text.
- **Test:** measures accuracy on your own labelled samples and sets the strictness.
- **Private mode:** local comparison and reference checks only. Nothing is sent or saved online.
- Numbered sources, one-tap match details and issue-by-issue navigation, in light and dark.
- Reads two-column and scanned PDFs (English).

## Run it

**As a website:** it is a static page. In the repo settings, open Pages and deploy from the `main` branch, root folder. Paper search, file comparison, scanned PDFs and reference checks work for everyone. The web check, AI check and Humanise need the visitor's own Claude API key, which is kept only until the tab closes.

Security: a strict content security policy lets the site run only its own bundled code (`vendor/`) and contact only OpenAlex, Anthropic and Google Fonts. There is no server, no analytics and no stored drafts. Never put an API key in this repo.

**As a Claude artifact:** ask Claude to publish `index.html` and `ocr-eng.json` with these capabilities. No API key is needed.

```json
{"sample": {"webSearch": true}, "downloads": {}, "user": {}, "db": {},
 "mcp": {"servers": [{"server": "Firecrawl", "tools": ["firecrawl_scrape"]}]}}
```

## Limits

- Most paywalled papers are covered by title and abstract only. Student papers and the private Turnitin and iThenticate databases are not covered.
- AI scores are estimates, not proof.
- Not affiliated with IEEE, Turnitin or iThenticate.

## Test

`tests/test_app.py` runs the page in Chromium with stand-in Claude replies:

```sh
pip install playwright reportlab pillow python-docx && playwright install chromium
npm pack pdfjs-dist@3.11.174 mammoth@1.8.0 docx@8.5.0 jszip@3.10.1 tesseract.js@5.1.1 tesseract.js-core@5.1.1
python tests/test_app.py
```

## Credits

Writing rules adapted from [blader/humanizer](https://github.com/blader/humanizer). File comparison follows the approach in [blingenf/copydetect](https://github.com/blingenf/copydetect). Both MIT, see `THIRD_PARTY_LICENSES`. Bundled libraries: `vendor/LICENSES.txt`. `ocr-eng.json` holds the English Tesseract language data (Apache-2.0).
