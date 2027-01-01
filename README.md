# Draft check

One-page plagiarism checker, AI-writing checker and humaniser for papers.

- **Report:** checks every sentence against public web pages and links the sources. AI writing is flagged only when two readings agree.
- **Compare with my files:** finds runs of 6+ matching words against your own PDFs, in the browser.
- **Humanise:** rewrites flagged parts, keeps citations and numbers, exports to Word.
- **IEEE:** similarity limits, citation and reference check, AI disclosure text.

## Run it

`index.html` is a Claude artifact. Ask Claude to publish it as an artifact with these capabilities:

```json
{"sample": {"webSearch": true}, "downloads": {}}
```

Opened as a plain web page (or on GitHub Pages), only file reading, **Compare with my files** and the citation check work. The web check, AI check and rewriting need Claude.

## Limits

- Web search cannot see paywalled papers or the private Turnitin and iThenticate databases.
- AI scores are estimates, not proof.
- Not affiliated with IEEE, Turnitin or iThenticate.

## Test

`tests/test_app.py` runs the page in Chromium with stand-in Claude replies:

```sh
pip install playwright reportlab && playwright install chromium
npm pack pdfjs-dist@3.11.174 mammoth@1.8.0 docx@8.5.0
python tests/test_app.py
```

## Credits

Writing rules adapted from [blader/humanizer](https://github.com/blader/humanizer). File comparison follows the approach in [blingenf/copydetect](https://github.com/blingenf/copydetect). Both MIT, see `THIRD_PARTY_LICENSES`.
