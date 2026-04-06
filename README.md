# claude-skills

Personal Claude Code custom skills (slash commands).

## Installation

Copy any skill directory from `skills/` into `~/.claude/skills/`:

```bash
cp -r skills/<skill-name> ~/.claude/skills/
```

Then open a new Claude Code session — skills are picked up automatically.

## Skills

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
