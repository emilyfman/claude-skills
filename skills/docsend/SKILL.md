---
name: docsend
description: Download a DocSend link (deck, memo, or dataroom document) as a PDF into ~/Desktop/pitch decks/, named after what's actually on the first page. Handles email-verification gates and dataroom links (docsend.com/view/<room>/d/<doc>) that docsend2pdf.com cannot. Triggers on /docsend <url> or "download this docsend".
---

# DocSend → PDF

Download the DocSend document at the given URL and file it in `~/Desktop/pitch decks/`.

All heavy lifting is in `scripts/scrape.py` (uv inline-deps script). It scrapes the DocSend viewer directly — do NOT use the docsend2pdf.com API; it fails permanently on dataroom document links (`/view/<room>/d/<doc>`) with "Unable to download document data".

## Steps

1. **Try the saved session first.** A persistent cookie jar at `~/.cache/docsend/cookies.txt` keeps prior email verifications alive (a verified dataroom grants access to all its documents):

   ```bash
   uv run ~/.claude/skills/docsend/scripts/scrape.py "<url>" --out /tmp/docsend_download.pdf
   ```

   Exit 0 → PDF saved, go to step 4. Exit 2 → gated, continue.

2. **Trigger the email gate** (sends a one-time verification link to the email):

   ```bash
   uv run ~/.claude/skills/docsend/scripts/scrape.py "<url>" --request-email emily@primary.vc
   ```

   If it prints that access may already be granted, retry step 1 before bothering with email.

3. **Get the verification link and complete.**
   - If the Gmail MCP is connected in this session, search the inbox for the newest DocSend email ("verify that you own this email address", arrives within ~a minute) and extract the link (a `track.pstmrk.it` URL wrapping `docsend.com/presentation_users/...`).
   - Otherwise ask the user to paste it, with this exact caveat: **copy the link address without clicking it** — the link is single-use and must be visited from the script's session, not their browser.
   - Then:

   ```bash
   uv run ~/.claude/skills/docsend/scripts/scrape.py "<url>" --verify-link "<link>" --out /tmp/docsend_download.pdf
   ```

   If it reports the link expired/used, go back to step 2 for a fresh email.

4. **Name and file it.** Render page 1 and look at it yourself — do not blindly trust any single heading, and ignore the `emily@primary.vc` viewer watermark (a past run misnamed a memo "Primary Deck" because of it):

   ```bash
   uv run --with PyMuPDF python3 -c "import fitz; fitz.open('/tmp/docsend_download.pdf')[0].get_pixmap(dpi=100).save('/tmp/docsend_p1.png')"
   ```

   Read the PNG. If it's a company pitch deck, name it `<Company> Deck.pdf`; otherwise use the document's actual title. Copy to `~/Desktop/pitch decks/` (create if missing; append ` (2)` etc. rather than overwrite).

5. **Report** the saved path, page count, and a one-line description of what the document is.

## Notes

- MuPDF "ICC profile (N=3) is not Gray" warnings during download are harmless — ignore them.
- If the viewer HTML has no `data-pagenum` markers, the script dumps the HTML next to the output path for inspection (exit 3) — look for a passcode form or an unusual viewer type and adapt.
- DocSend verification links expire quickly and are strictly one-time; if in doubt, request a fresh email rather than retrying an old link.
