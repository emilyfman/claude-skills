# claude-skills

Personal Claude Code custom skills (slash commands).

## Installation

Copy any skill directory from `skills/` into `~/.claude/skills/`:

```bash
cp -r skills/<skill-name> ~/.claude/skills/
```

Then open a new Claude Code session — skills are picked up automatically.

## Skills
### `/funnel-analysis`

Refreshes Emily's venture pipeline funnel from Google Calendar (trailing 36 months)
and reports stage counts, conversion rates, and new items needing review. Runs the
codified pipeline at `~/Desktop/projects/pipeline-funnel-analysis` (`refresh.py`),
regenerates the interactive `funnel.html` + editable workbook, and knows the
workbook edit → `ingest_edits.py` correction loop. Triggers on `/funnel-analysis`,
"refresh my funnel", "rerun the funnel analysis".


### `/docsend`

Downloads a DocSend link (deck, memo, or dataroom document) as a PDF into `~/Desktop/pitch decks/`, named after what's actually on the first page.

**Usage:**
```
/docsend https://docsend.com/view/abc123
/docsend https://docsend.com/view/<room>/d/<doc>
```

**What it does:**
1. Scrapes the DocSend viewer directly (page images → PDF), so it handles dataroom document links that converter services like docsend2pdf.com choke on
2. Handles email-verification gates: triggers the verification email, then completes it with the one-time link (fetched from Gmail if the MCP is connected, otherwise you paste it)
3. Keeps a persistent session in `~/.cache/docsend/` so a verified dataroom grants access to all its documents across sessions
4. Reads the first page to name the file (`<Company> Deck.pdf` for pitch decks, the document title otherwise)

**Requirements:** `uv` (script deps are inline). Gmail MCP optional but removes the copy-paste step.

### `/running-late`

Sends a "heads up, I'm running late" email to external attendees of your next meeting today.

**Usage:**
```
/running-late
/running-late 10 minutes, back to back calls
```

**What it does:**
1. Looks up your next meeting on Google Calendar (today only)
2. Filters to external attendees (skips `@primary.vc`)
3. Drafts a short, warm email — incorporating any context you pass as arguments
4. Shows you the draft for review before sending
5. Sends via Gmail on confirmation

**Requirements:** Google Calendar and Gmail MCP servers connected in Claude Code.
